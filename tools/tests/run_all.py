"""Run all the simulated-browser tests. Usage (from the repository folder):  python tools/tests/run_all.py"""
import os,subprocess,sys
here=os.path.dirname(os.path.abspath(__file__));bad=0
for t in ['t_reg.py','t_review.py']:
    print('=== '+t);bad|=subprocess.call([sys.executable,os.path.join(here,t)])
print('\nALL PASSED' if not bad else '\nSOME CHECKS FAILED (see FAIL lines above)')
sys.exit(1 if bad else 0)
