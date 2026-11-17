import subprocess
def run(*cmd):
    r = subprocess.run(list(cmd), capture_output=True, text=True)
    print(f'{cmd[0]:20s} rc={r.returncode}', (r.stderr + r.stdout)[-150:].replace('\n', ' | '))
    return r.returncode

run('.venv/Scripts/python.exe', '-c', "import subprocess; r=subprocess.run(['git','add','-A'],capture_output=True,text=True); open('git_commit_state.txt','w').write('add_rc=%d'%r.returncode); print('add rc',r.returncode)")
cmd = ['git','commit','-q','-m','2026-11-17 fixes 1-6: atomic registry I/O, idempotency bridge, registry rebuild, batch embedding, key rotation, detached runner scaffold, Ia_local.py reconstruction']
r = subprocess.run(cmd, capture_output=True, text=True)
print('commit rc', r.returncode, (r.stdout+r.stderr)[-200:].replace('\n',' | '))
open('git_commit_state.txt','a').write('commit_rc=%d'%r.returncode)
