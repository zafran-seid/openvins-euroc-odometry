source /opt/ros/humble/setup.bash
source ~/openvins_ws/install/setup.bash
cd ~/results
GT=~/openvins_ws/src/open_vins/ov_data/euroc_mav/V1_01_easy.txt
for N in 2 3; do
  setsid ros2 launch ov_msckf subscribe.launch.py config:=euroc_mav rviz_enable:=true > run${N}_openvins.log 2>&1 &
  L=$!
  setsid python3 record_pose.py run${N}_estimate.txt &
  R=$!
  sleep 10
  ros2 bag play ~/datasets/V1_01_easy
  sleep 3
  kill -TERM -- -$L -$R
  sleep 5
  pkill -f run_subscribe_msckf; pkill -f record_pose.py
  (
    source ~/evo_env/bin/activate
    for p in trans_part angle_deg; do
      echo "=== ATE $p"; evo_ape tum $GT run${N}_estimate.txt -a -r $p
      echo "=== RPE $p 8 m"; evo_rpe tum $GT run${N}_estimate.txt -a -r $p -d 8 -u m --all_pairs
    done
  ) > run${N}_metrics.txt
done
wc -l run[123]_estimate.txt
grep -E "===|rmse" run[23]_metrics.txt
