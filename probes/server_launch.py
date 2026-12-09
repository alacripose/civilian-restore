import argparse
import pathlib
import subprocess

from classic import session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--game", required=True)
    parser.add_argument("--map", default="dl_midtown")
    parser.add_argument("--port", type=int, default=27115)
    parser.add_argument("--bots", type=int, default=5)
    parser.add_argument("--log", required=True)
    options = parser.parse_args()
    root = pathlib.Path(options.game)
    executable = root / "game" / "bin" / "win64" / "deadworks.exe"
    arguments = session.server_arguments(root, options.map, options.port)
    arguments += ["+citadel_spawn_practice_bots_count", str(options.bots)]
    command, environment = session._launch(executable, arguments, steam=False)
    target = pathlib.Path(options.log)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("wb") as log:
        process = subprocess.Popen(command, cwd=str(root), env=environment, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=log, start_new_session=True)
    print(process.pid)


if __name__ == "__main__":
    main()
