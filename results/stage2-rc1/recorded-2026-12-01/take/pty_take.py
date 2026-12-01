#!/usr/bin/env python3
"""Record a local interactive shell as an asciicast v2 file (output, typed input, markers), driven by a step list.
Runs ON the B70 (started detached with setsid nohup), so an SSH drop cannot cut a take. Shell: bash --norc --noprofile -i.

The take is the terminal exactly as it was: every byte the B70 sent, with its arrival time. Commands are typed one
key at a time at a human pace. Steps before the first "mark" are off-camera setup (login banner, exports, prompt);
the editor renders only between markers. Usage: pty_take.py STEPS.json OUT.cast
"""
import fcntl, json, os, pty, re, select, struct, sys, termios, time

COLS, ROWS = 104, 30


def main(steps_path, out_path):
    steps = json.load(open(steps_path))
    argv = ['bash', '--norc', '--noprofile', '-i']
    pid, fd = pty.fork()
    if pid == 0:
        os.environ['TERM'] = 'xterm-256color'
        os.environ['PS1'] = '$ '
        os.environ['DOCKER'] = 'sudo -n docker'
        os.execvp(argv[0], argv)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack('HHHH', ROWS, COLS, 0, 0))
    out = open(out_path, 'w')
    t0 = time.time()
    out.write(json.dumps({'version': 2, 'width': COLS, 'height': ROWS, 'timestamp': int(t0),
                          'env': {'TERM': 'xterm-256color'}}) + '\n')
    buf = ''
    log = open(out_path + '.driver.log', 'a')

    def note(msg):
        log.write(f'{time.time() - t0:9.3f} {msg}\n'); log.flush()

    def ev(kind, data):
        out.write(json.dumps([round(time.time() - t0, 6), kind, data]) + '\n'); out.flush()

    def pump(timeout):
        nonlocal buf
        r, _, _ = select.select([fd], [], [], timeout)
        if r:
            try:
                data = os.read(fd, 65536)
            except OSError:
                return False
            if not data:
                return False
            s = data.decode('utf-8', 'replace')
            ev('o', s)
            buf = (buf + s)[-20000:]
        return True

    esc = re.compile(r'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b[()][0-9A-Za-z]|\x1b[=>]')

    def wait_for(pattern, timeout):
        nonlocal buf
        rx = re.compile(pattern, re.S)
        end = time.time() + timeout
        while time.time() < end:
            if rx.search(esc.sub('', buf)):
                return True
            if not pump(0.2):
                return False
        return False

    def type_text(text, cps):
        for ch in text:
            os.write(fd, ch.encode())
            ev('i', ch)
            delay = 1.0 / cps
            if ch == ' ':
                delay *= 1.6
            t_end = time.time() + delay
            while time.time() < t_end:
                pump(max(0, t_end - time.time()))

    for i, st in enumerate(steps):
        kind = st['do']
        note(f'step {i} {json.dumps(st)}')
        if kind == 'expect':
            ok = wait_for(st['re'], st.get('timeout', 60))
            note(f'  expect -> {ok}')
            if not ok and st.get('required', True):
                note('  ABORT: expectation not met'); break
        elif kind == 'send':  # off-camera, sent at once
            buf = ''
            os.write(fd, (st['text'] + '\n').encode()); ev('i', st['text'] + '\n')
        elif kind == 'type':  # on-camera, typed
            buf = ''
            type_text(st['text'], st.get('cps', 11))
            t_end = time.time() + st.get('pause_before_enter', 0.6)
            while time.time() < t_end:
                pump(max(0, t_end - time.time()))
            os.write(fd, b'\r'); ev('i', '\r')
        elif kind == 'mark':
            ev('m', st['label']); note(f"  MARK {st['label']}")
        elif kind == 'sleep':
            t_end = time.time() + st['s']
            while time.time() < t_end:
                pump(max(0, t_end - time.time()))
    note('steps finished; closing')
    try:
        os.write(fd, b'exit\n')
        end = time.time() + 5
        while time.time() < end and pump(0.2):
            pass
    except OSError:
        pass
    out.close()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
