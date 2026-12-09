F=/srv/deadlock-classic/session/sessions/scratch-match-0005.json
echo "=== before ==="
python3 -c "import json;d=json.load(open('$F'));print('game_tunnel',d.get('engine',{}).get('game_tunnel'));print('relay',d.get('engine',{}).get('relay'));print('session',d.get('session_id'))"
python3 -c "import json;p='$F';d=json.load(open(p));e=d.setdefault('engine',{});e['game_tunnel']='https://societies-corrected-being-urgent.trycloudflare.com';e['relay']='127.0.0.1:8798';json.dump(d,open(p,'w'),indent=2);print('written',e['game_tunnel'])"
echo "=== after ==="
python3 -c "import json;d=json.load(open('$F'));print('game_tunnel',d.get('engine',{}).get('game_tunnel'))"
