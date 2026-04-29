import os
import torch

import torch
import torch.nn as nn
from tqdm import tqdm


def autopad(k, p=None):
    # Pad to 'same'
    if p is None:
        p = k // 2 if isinstance(k, int) else [x // 2 for x in k]  # auto-pad
    return p


class Conv(nn.Module):
    # Standard convolution
    # ch_in, ch_out, kernel, stride, padding, groups
    def __init__(self, c1, c2, k=1, s=1, p=None, g=1, act=True):
        super(Conv, self).__init__()
        self.conv = nn.Conv2d(c1, c2, k, s, autopad(k, p), groups=g, bias=False)
        self.bn = nn.BatchNorm2d(c2)
        self.act = nn.Hardswish() if act else nn.Identity()

    def forward(self, x):
        return self.act(self.bn(self.conv(x)))

    def fuseforward(self, x):
        return self.act(self.conv(x))


class Ensemble(nn.ModuleList):
    # Ensemble of models
    def __init__(self):
        super(Ensemble, self).__init__()

    def forward(self, x, augment=False):
        y = []
        for module in self:
            y.append(module(x, augment)[0])
        # y = torch.stack(y).max(0)[0]  # max ensemble
        # y = torch.cat(y, 1)  # nms ensemble
        y = torch.stack(y).mean(0)  # mean ensemble
        return y, None  # inference, train output


def attempt_load8(weights, map_location=None):

    model = Ensemble()
    for w in weights if isinstance(weights, list) else [weights]:
        ckpt = torch.load(w, map_location=map_location)
        model.append(ckpt["model"].float().fuse().eval())

    # Compatibility updates
    for m in tqdm(model.modules()):
        if type(m) in [nn.Hardswish, nn.LeakyReLU, nn.ReLU, nn.ReLU6]:
            m.inplace = True  # pytorch 1.7.0 compatibility
        elif type(m) is Conv:
            m._non_persistent_buffers_set = set()  # pytorch 1.6.0 compatibility

    if len(model) == 1:
        return model[-1]  # return model
    else:
        print("Ensemble created with %s\n" % weights)
        for k in ["names", "stride"]:
            setattr(model, k, getattr(model[-1], k))
        return model  # return ensemble


def select_device(device="", batch_size=None):
    # device = 'cpu' or '0' or '0,1,2,3'
    cpu_request = device.lower() == "cpu"
    if device and not cpu_request:  # if device requested other than 'cpu'
        os.environ["CUDA_VISIBLE_DEVICES"] = device  # set environment variable
        assert torch.cuda.is_available(), "CUDA unavailable, invalid device %s requested" % device  # check availablity

    cuda = False if cpu_request else torch.cuda.is_available()
    if cuda:
        c = 1024 ** 2  # bytes to MB
        ng = torch.cuda.device_count()
        if ng > 1 and batch_size:  # check that batch_size is compatible with device_count
            assert batch_size % ng == 0, "batch-size %g not multiple of GPU count %g" % (batch_size, ng)
        x = [torch.cuda.get_device_properties(i) for i in range(ng)]
        s = f"Using torch {torch.__version__} "
        for i in range(0, ng):
            if i == 1:
                s = " " * len(s)

    return torch.device("cuda:0" if cuda else "cpu")


if __name__ == "__main__":

    import argparse
    from utils.general import increment_path
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_weights", type=str, default="/workspace/model/model.pt", help="initial weights path")
    parser.add_argument('--project', default='runs/train', help='save to project/name')
    parser.add_argument('--name', default='exp', help='save to project/name')
    parser.add_argument('--exist-ok', action='store_true', help='existing project/name ok, do not increment')
    parser.add_argument("--device", type=str, default="cpu", help="device")
    parser.add_argument("--dtype", type=str, default="8", help="dtype")
    opt = parser.parse_args()

    device = select_device(opt.device)
    model = attempt_load8(opt.in_weights, map_location=device)
    model.to(device).eval()
    # model_int8 = torch.quantization.quantize_dynamic(model,{torch.nn.Linear},dtype=torch.qint8)
    # model.to(device).eval()
    model.half()
    opt.save_dir = str(increment_path(Path(opt.project) / opt.name, exist_ok=opt.exist_ok))
    wdir = Path(opt.save_dir)
    wdir.mkdir(parents=True, exist_ok=True)
    torch.save(model, f"{wdir}/model.pt")
    print("done.")

    print(
        "-[INFO] before: {} kb, after: {} kb".format(
            os.path.getsize(opt.in_weights), os.path.getsize(f"{wdir}/model.pt")
        )
    )
    compression = os.path.getsize(f"{wdir}/model.pt") / os.path.getsize(opt.in_weights)

    # 在/model目录输出压缩比结果
    with open(f"{wdir}/result.txt", "w") as f:
        f.write(str(compression))
