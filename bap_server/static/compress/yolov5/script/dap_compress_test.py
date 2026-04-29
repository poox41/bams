if __name__ == "__main__":
    import argparse
    import os

    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=str, default="/workspace/result/model.pt", help="initial weights path")
    parser.add_argument("--project", type=str, default="/workspace/result", help="output weights path")
    parser.add_argument('--data', type=str, default='/workspace/dataset/dataset.yaml', help='*.data path')
    opt = parser.parse_args()
    os.system(f"python3 /workspace/code/test.py --weights {opt.weights} --project {opt.project} --name ''"
              f" --data {opt.data} --batch-size 1 --exist-ok --quantity")
