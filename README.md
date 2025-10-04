# SWE Eval

## Install

```bash
cd swebench
pip install -e .

cd ../mini-swe-agent
pip install -e .
```

## Testing

1. First follow `mini-swe-agent/xsy/run.sh` to **force** a local test
2. Then copy necessary inference results 
    + from `mini-swe-agent/xsy/last_swebench_single_run.traj.json`
    + to `swebench/xsy/test_pred.jsonl`
    + REMARK: only copy instance-id and model-patch
3. Finally follow `swebench/xsy/run.sh`
    + The results should be at `swebench/model_name.my_first_evaluation.json``