"""Make the storybook scene pictures through the repository's Gemini image workflow.
Usage: python3 img.py request.json out_dir
request.json: {"prompts": [{"text": ..., "refs": ["refs/henry.png", ...]}, ...] (1 to 16),
               "refs": {"refs/henry.png": "REPO/shorts/sitcom_storybook/refs/henry.png", ...}}
"REPO/" is replaced by this repository's root folder."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'shorts'))
from make_countdown import images_github
req = json.load(open(sys.argv[1])); out = sys.argv[2]
refs = {k: v.replace('REPO/', REPO + '/') for k, v in req.get('refs', {}).items()}
images_github(req['prompts'], out, wait=1500, ref_files=refs)
print('ok', out)
