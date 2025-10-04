# # Example: run gold patch
# python -m swebench.harness.run_evaluation \
#     --max_workers 1 \
#     --instance_ids sympy__sympy-20590 \
#     --predictions_path gold \
#     --run_id validate-gold

# Before running this bash, after running mini-swe-agent:
# Copy instance-id and model-patch to xsy/test-pred.jsonl
# Which indicates inference results

python -m swebench.harness.run_evaluation \
    --dataset_name princeton-nlp/SWE-bench_Verified \
    --predictions_path xsy/test_pred.jsonl \
    --max_workers 1 \
    --run_id my_first_evaluation
