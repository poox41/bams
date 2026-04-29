cd dap
mkdir -p /nfs/dap/data/dataset/unstructured
decision_path=$(cd "$(dirname "$0")";pwd)
cp -r $decision_path/unstructured /nfs/dap/data/dataset
cp -r $decision_path/default_ocr/ /nfs/dap/data
cp -r $decision_path/sfztest/ /nfs/dap/data
chmod 777 /nfs/dap/data
sed -i "s/{IP}/$1/g" $decision_path/DAP-pro.yaml
#sed -i "s/{IP}/$1/g" $decision_path/dap-manager.yaml
#kubectl apply -f $decision_path/dap-manager.yaml
kubectl apply -f $decision_path/DAP-ocr.yaml
kubectl apply -f $decision_path/DAP-pro.yaml
