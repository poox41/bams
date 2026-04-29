import os
import json
import shutil

COMPRESS_DIR = "/workspace/compress"
CODE_DIR = "/workspace/code"
RESULT_DIR = "/workspace/result"
DATASET_DIR = "/workspace/dataset"
MODEL_DIR = "/workspace/model"
PRE_TRAIN_MODEL_DIR = "/workspace/pretrain"


def main(opt):
    # step1 将slim.py复制到/code目录
    os.system(f"cp -rf {COMPRESS_DIR}/dap_compress_slim.py {CODE_DIR}")
    os.system(f"cp -rf {COMPRESS_DIR}/dap_compress_test.py {CODE_DIR}")
    os.system(f"cp -rf {COMPRESS_DIR}/dap_compress_val2.py {CODE_DIR}")
    # step2 执行压缩任务，
    # 根据压缩策略选择不同的文件执行
    code = int()
    if opt.strategy == "pruning":
        mode = opt.mode
        if mode == "Sparse":
            code = os.system(
                f"python3 {CODE_DIR}/train_sparsity.py --st --sr {opt.sr} --data {DATASET_DIR}/dataset.yaml "
                f"--weight {MODEL_DIR}/{opt.weights} --cfg {CODE_DIR}/{opt.cfg} --adam --epochs {opt.epochs} "
                f"--hyp {CODE_DIR}/data/hyp.scratch.yaml --project {RESULT_DIR} --name '' --exist-ok --workers 0"
            )
        elif mode == "Prune":
            code = os.system(
                f"python3 {CODE_DIR}/prune.py --weights {MODEL_DIR}/{opt.weights} --percent {opt.percent} --name '' "
                f" --data {DATASET_DIR}/dataset.yaml --project {RESULT_DIR} --cfg {CODE_DIR}/{opt.cfg} --exist-ok "
                f"--batch-size 1"
            )
        elif mode == "FineTuning":
            code = os.system(
                f"python3 {CODE_DIR}/finetune_pruned.py --weights {MODEL_DIR}/{opt.weights} --adam "
                f"--epochs {opt.epochs} --data {DATASET_DIR}/dataset.yaml --project {RESULT_DIR} "
                f"--hyp {CODE_DIR}/data/hyp.scratch.yaml --name '' --exist-ok --batch-size 1"
            )
            if code != 0:
                raise RuntimeError(f"compress model failed code: {code}")
            print("after size:", os.path.getsize(f"{RESULT_DIR}/last.pt"), "before size:", os.path.getsize(f"{MODEL_DIR}/{opt.weights}"))
            compression = os.path.getsize(f"{RESULT_DIR}/last.pt") / os.path.getsize(f"{MODEL_DIR}/{opt.weights}")
            f = open(f'{RESULT_DIR}/result.txt', "w")
            f.write(str(compression))
            f.close()

            os.system(
                f"python3 {CODE_DIR}/test.py --weights {RESULT_DIR}/last.pt --project {RESULT_DIR} --name ''"
                f" --data {DATASET_DIR}/dataset.yaml --batch-size 1 --exist-ok"
            )
            result_json_file = f"{RESULT_DIR}/result.json"
            if os.path.exists(result_json_file):
                with open(result_json_file) as f:
                    content = json.load(f)
            content["compression"] = compression

            with open(result_json_file, "w") as f:
                json.dump(content, f)
            # 训练完导出torchscript用于部署
            try:
                os.system(f"python3 {CODE_DIR}/models/export.py --weights {RESULT_DIR}/last.pt --save_dir {RESULT_DIR}")
            except Exception as e:
                print("WARNING: export torchscript failed pls check export.py %s" % (str(e)))
    elif opt.strategy == "distilling":
        code = os.system(
            f"python3 {CODE_DIR}/train.py --data {DATASET_DIR}/dataset.yaml "
            f"--weights {PRE_TRAIN_MODEL_DIR}/yolov5s.pt --cfg {CODE_DIR}/{opt.cfg} --distill --epochs {opt.epochs} "
            f"--hyp {CODE_DIR}/data/hyp.scratch.yaml --project {RESULT_DIR} --name '' --exist-ok --batch-size 1 "
            f"--temperature {opt.temperature} --t_weights {MODEL_DIR}/{opt.weights}"
        )
        if code != 0:
            raise RuntimeError(f"compress model failed code: {code}")
        os.system(
            f"python3 {CODE_DIR}/test.py --weights {RESULT_DIR}/last.pt --project {RESULT_DIR} --name ''"
            f" --data {DATASET_DIR}/dataset.yaml --batch-size 1 --exist-ok"
        )
        # 训练完导出torchscript用于部署
        try:
            os.system(f"python3 {CODE_DIR}/models/export.py --weights {RESULT_DIR}/last.pt --save_dir {RESULT_DIR}")
        except Exception as e:
            print("WARNING: export torchscript failed pls check export.py %s" % (str(e)))
    else:
        code = os.system(f"python3 {CODE_DIR}/dap_compress_slim.py --project {RESULT_DIR} --name '' --exist-ok")

        # step3 执行测试任务
        test_file = check_test_file()
        if test_file:
            code = os.system(
                f"python3 {CODE_DIR}/{test_file} --weights {RESULT_DIR}/model.pt "
                f" --project {RESULT_DIR} --data {DATASET_DIR}/dataset.yaml"
            )
            if code != 0:
                raise RuntimeError(f"compress model test failed code: {code}")
        else:
            print("WARNING: have no test file, can not get precision and accuracy!")

        content = {}
        # step4 获取精确度和准确度
        result_json_file = f"{RESULT_DIR}/result.json"
        result_txt_file = f"{RESULT_DIR}/result.txt"
        if os.path.exists(result_json_file):
            with open(result_json_file) as f:
                content = json.load(f)

        with open(result_txt_file) as f:
            comp = f.read()
        content["compression"] = comp

        # step5 重写result.json
        with open(result_json_file, "w") as f:
            json.dump(content, f)
        # 训练完导出torchscript用于部署
        try:
            os.system(f"python3 {CODE_DIR}/models/export.py --weights {RESULT_DIR}/model.pt --save_dir {RESULT_DIR}"
                      f" --quantity")
        except Exception as e:
            print("WARNING: export torchscript failed pls check export.py %s" % (str(e)))
    if code != 0:
        raise RuntimeError(f"compress model failed code: {code}")
    clear_path()


def clear_path():
    """清理环境中的压缩脚本"""
    shutil.rmtree(f"{CODE_DIR}/__pycache__", True)
    shutil.rmtree(f"{CODE_DIR}/runs", True)
    shutil.rmtree(f"{CODE_DIR}/dap_compress_val2.py", True)
    shutil.rmtree(f"{CODE_DIR}/dap_compress_slim.py", True)


def check_test_file():
    """yolov5版本的差异，测试文件名称可能为'test.py' or 'val.py'"""
    if os.path.exists(f"{CODE_DIR}/val.py"):
        # 执行文件位val2.py
        return "dap_compress_val2.py"
    elif os.path.exists(f"{CODE_DIR}/test.py"):
        return "dap_compress_test.py"
    else:
        return ""


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--strategy", default="pruning", type=str, help="压缩策略")
    parser.add_argument("--mode", type=str, default="Sparse", help="剪枝操作的操作模式")
    parser.add_argument("--sr", type=float, default=0.0001, help="稀疏度")
    parser.add_argument("--cfg", type=str, default="/workspace/code/models/yolov5s.yaml", help="model.yaml path")
    parser.add_argument("--data", default="/workspace/dataset/dataset.yaml", type=str, help="数据集配置文件路径")
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--weights", type=str, default="model.pt", help="预训练模型的存储位置")
    parser.add_argument("--st", action="store_true", help="开关参数")
    parser.add_argument("--adam", default=True, action="store_true", help="优化器")
    parser.add_argument("--percent", type=float, default=0.9, help="prune percentage")
    parser.add_argument('--temperature', type=int, default=20, help='temperature in distilling training')

    opt = parser.parse_args()
    print(opt)
    try:
        main(opt)
    except Exception as e:
        clear_path()
        raise e
