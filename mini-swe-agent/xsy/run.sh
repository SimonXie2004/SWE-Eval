# # Default testing behaviour: run in docker
# mini-extra swebench-single \
#     --subset verified \
#     --split test \
#     --model openai/gpt-4o \
#     -i sympy__sympy-15599


# ===================================================

# Alternative: mock the docker env and run in local
sudo rm -rf /testbed/*
git clone https://github.com/sympy/sympy.git
cd sympy
git checkout 73b3f90093754c5ed1561bd885242330e3583004 # environment_setup_commit
# xsy TODO: this step needs confirmation since no dockerfile 
pip install . # install env commit state locally
git checkout 5e17a90c19f7eecfa10c1ab872648ae7e2131323 # base_commit for agent to fix
sudo mkdir /testbed
cd ..
shopt -s dotglob
sudo mv ./sympy/* /testbed/
shopt -u dotglob
sudo chown $USER:$USER /testbed
# sudo chown root:root /testbed # revert
cd /testbed

mini-extra swebench-single \
    --subset verified \
    --split test \
    --environment-class local \
    --model openai/gpt-4o \
    -i sympy__sympy-15599

cp ~/.config/mini-swe-agent/last_swebench_single_run.traj.json ./