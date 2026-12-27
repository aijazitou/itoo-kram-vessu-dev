"""Run all the simulated-browser tests. Usage (from the repository folder):  python tools/tests/run_all.py"""
import os,subprocess,sys
if '--verbose' in sys.argv:os.environ['VERBOSE']='1'
here=os.path.dirname(os.path.abspath(__file__));bad=0
for t in ['t_data.py','t_reg.py','t_children.py','t_links.py','t_review.py','t_news.py','t_share.py','t_preview.py','t_related.py','t_kinship.py','t_quiz.py','t_history.py','t_app.py','t_tree.py','t_guest.py','t_me.py','t_new.py','t_concurrency.py','t_photos.py']:
    print('=== '+t);bad|=subprocess.call([sys.executable,os.path.join(here,t)])
print('=== t_daily.mjs');bad|=subprocess.call(['node',os.path.join(here,'t_daily.mjs')])
print('\nALL PASSED' if not bad else '\nSOME CHECKS FAILED (see FAIL lines above)')
sys.exit(1 if bad else 0)
