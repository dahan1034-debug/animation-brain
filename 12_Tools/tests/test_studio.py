import json
import subprocess
from pathlib import Path

import numpy as np
import pytest

from studio_os.common import ROOT, safe_id
from studio_os.index import cosine, rebuild, search, vector
from studio_os.media import colors, frame_metrics, orientation, probe, qa
from studio_os.orchestrator import decide, parse_scores, plan, score
from studio_os.pilot import DURATION, FPS, HEIGHT, SHOTS, VO, WIDTH, frame_at, make_background
from studio_os.voice import Espeak, fit, soundtrack


def test_catalog_unique_and_detailed():
    data=json.loads((ROOT/'01_Channel_Intelligence/catalog.json').read_text())
    assert len(data['videos'])==72
    assert len({item['id'] for item in data['videos']})==72
    assert sum('duration' in item for item in data['videos'])==6
    assert data['channel_id']=='UC-xRq-D2HiXAYgBtibZnVFg'


def test_orientation_and_ids():
    assert orientation(1920,1080)=='horizontal'
    assert orientation(1080,1920)=='vertical'
    assert orientation(1080,1080)=='square'
    assert orientation(0,0)=='unknown'
    with pytest.raises(ValueError): safe_id('../bad')


def test_score_and_plan(tmp_path,monkeypatch):
    assert score({})==(60.0, {key:3 for key in ['clarity','psychological','visual','hook','retention','originality','consistency']})
    assert score({key:5 for key in ['clarity','psychological','visual','hook','retention','originality','consistency']})[0]==100
    with pytest.raises(ValueError): score({'clarity':6})
    assert parse_scores('clarity=5,hook=4')=={'clarity':5,'hook':4}
    assert decide({'clarity':5,'psychological':5,'visual':5,'hook':5,'retention':4,'originality':4,'consistency':4})['recommendation']=='proceed'
    assert decide({'clarity':5}, retention=0.2)['recommendation']=='revise'


def test_index_semantic_synonyms(tmp_path):
    assert cosine(vector('focus'),vector('attention'))>0
    db=tmp_path/'index.sqlite3'
    assert rebuild(db)>10
    results=search('live action footage',8,db)
    assert results
    assert any('06_Style_Skill' in item['path'] for item in results)


def test_pilot_timeline_and_frame():
    assert SHOTS[0]['start']==0 and SHOTS[-1]['end']==DURATION
    assert all(a['end']==b['start'] for a,b in zip(SHOTS,SHOTS[1:]))
    assert all(a['end']<=b['start'] for a,b in zip(VO,VO[1:]))
    assert (WIDTH,HEIGHT,FPS)==(1920,1080,24)
    background=make_background()
    image=frame_at(1,background)
    assert image.size==(1920,1080)
    assert np.asarray(image).mean()>10


def test_colors_and_motion():
    frame=np.zeros((64,64,3),dtype=np.uint8); frame[:]=[0,0,255]
    assert colors(frame)[0]['hex']=='#FF0000'
    metrics,small=frame_metrics(frame,None)
    assert metrics['brightness']>0 and small.shape==(180,320)


def test_offline_voice_and_music():
    engine=Espeak()
    data=engine.synth('Start now.')
    assert len(data)>1000 and float(np.max(np.abs(data)))>0.1
    fitted=fit(data,engine.rate,22050,2)
    assert len(fitted)==44100
    music=soundtrack(1)
    assert len(music)==22050 and float(np.max(np.abs(music)))>0


def test_cli_help():
    result=subprocess.run(['.venv/bin/python','12_Tools/studio.py','--help'],cwd=ROOT,capture_output=True,text=True)
    assert result.returncode==0 and 'pilot' in result.stdout


def test_idea_scores_match_matrix():
    data=json.loads((ROOT/'13_Knowledge_Base/ideas.json').read_text())
    assert len(data['ideas'])==12
    assert all(item['score']==score(item['scores'])[0] for item in data['ideas'])
