sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
python3 /tmp/box_loop_axis.py --verify
