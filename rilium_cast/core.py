"""Offline, deterministic casting utilities. No model calls or visual claims."""
import copy
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / 'schemas/actor.schema.json').read_text(encoding='utf-8'))

class ValidationError(ValueError):
    pass

def _validate(value, schema, path='$'):
    """Validate the exact JSON Schema subset used by our actor schema."""
    if 'const' in schema and (type(value) is not type(schema['const']) or value != schema['const']):
        raise ValidationError(path + ': invalid constant')
    kind = schema.get('type')
    types = {'object': dict, 'array': list, 'string': str, 'integer': int}
    if kind and type(value) is not types[kind]:
        raise ValidationError(path + ': expected ' + kind)
    if kind == 'object':
        props = schema['properties']
        for key in schema.get('required', []):
            if key not in value:
                raise ValidationError(path + ': missing ' + key)
        if schema.get('additionalProperties') is False and set(value) - set(props):
            raise ValidationError(path + ': unknown fields ' + str(sorted(set(value)-set(props))))
        for key, item in value.items():
            if key in props:
                _validate(item, props[key], path + '.' + key)
    elif kind == 'array':
        if not schema.get('minItems', 0) <= len(value) <= schema.get('maxItems', 100000):
            raise ValidationError(path + ': invalid item count')
        for i, item in enumerate(value):
            _validate(item, schema['items'], path + '[' + str(i) + ']')
    elif kind == 'string':
        if not value.strip() or not schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', 100000):
            raise ValidationError(path + ': invalid string length')
        if 'pattern' in schema and re.fullmatch(schema['pattern'], value) is None:
            raise ValidationError(path + ': invalid identifier')
    elif kind == 'integer':
        if not schema.get('minimum', value) <= value <= schema.get('maximum', value):
            raise ValidationError(path + ': outside allowed range')

def validate_actor(actor):
    _validate(actor, SCHEMA)
    return actor

def validate_cast(actors):
    if type(actors) is not list or not 1 <= len(actors) <= 100:
        raise ValidationError('Cast must contain 1–100 actors')
    seen = set()
    for actor in actors:
        validate_actor(actor)
        if actor['id'] in seen:
            raise ValidationError('Duplicate actor id: ' + actor['id'])
        seen.add(actor['id'])
    return actors

def identity_lock(actor):
    validate_actor(actor)
    payload = {k: actor[k] for k in ('id', 'age', 'identity')}
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]

def compare_identity(baseline, candidate):
    validate_actor(baseline)
    validate_actor(candidate)
    differences = []
    for key in ('id', 'name', 'age', 'identity', 'negative_constraints'):
        if baseline[key] != candidate[key]:
            differences.append({'field': key, 'baseline': baseline[key], 'candidate': candidate[key]})
    return {'matches': not differences, 'differences': differences,
            'baseline_lock': identity_lock(baseline), 'candidate_lock': identity_lock(candidate),
            'scope': 'Text profile comparison only; does not verify image or video identity.'}

# Deliberately limited grammar: Chinese / English scene headings and NAME: dialogue.
SCENE = re.compile(r'^\s*(?:场景\s*\d+\s*[:：]|SCENE\s+\d+\s*[:：]|INT\.|EXT\.)', re.I)
DIALOGUE = re.compile(r'^\s*([^:：\n]{1,60})\s*[:：]\s*(.+)$')

def analyze_script(script):
    if not isinstance(script, str) or not script.strip() or len(script) > 100000:
        raise ValidationError('Script must be 1–100000 characters')
    roles, scenes = {}, []
    current = None
    for number, line in enumerate(script.splitlines(), 1):
        if not line.strip():
            continue
        if SCENE.match(line):
            current = {'number': len(scenes)+1, 'heading': line.strip(), 'source_line': number, 'characters': []}
            scenes.append(current)
            continue
        match = DIALOGUE.match(line)
        if match:
            name, speech = match.group(1).strip(), match.group(2).strip()
            if current is None:
                current = {'number': 1, 'heading': '未标明场景 / Unspecified', 'source_line': number, 'characters': []}
                scenes.append(current)
            role = roles.setdefault(name, {'name': name, 'dialogue_count': 0, 'scenes': [], 'evidence': []})
            role['dialogue_count'] += 1
            role['evidence'].append({'line': number, 'text': line.strip()})
            if current['number'] not in role['scenes']:
                role['scenes'].append(current['number'])
            if name not in current['characters']:
                current['characters'].append(name)
    return {'engine': 'offline-rules-v0.1', 'status': 'needs_human_review', 'roles': list(roles.values()),
            'scenes': scenes, 'limitations': ['只识别 场景 N：、SCENE N:、INT.、EXT. 场景行及 姓名：对白。',
            '不推断年龄、性别、族裔、心理或预算；纯动作角色可能遗漏；请人工确认角色需求。']}

def prompt(actor, scene, shot='medium shot', emotion='calm', wardrobe_index=0):
    validate_actor(actor)
    if type(wardrobe_index) is not int or not 0 <= wardrobe_index < len(actor['wardrobe']):
        raise ValidationError('Invalid wardrobe index')
    for value in (scene, shot, emotion):
        if not isinstance(value, str) or not value.strip() or len(value) > 5000:
            raise ValidationError('Scene, shot and emotion must be nonempty strings up to 5000 characters')
    return {'actor_id': actor['id'], 'identity_lock': identity_lock(actor),
            'positive': ' | '.join(['Original fictional adult character: '+actor['name'], 'Age: '+str(actor['age']),
                'Identity: '+json.dumps(actor['identity'], ensure_ascii=False), 'Wardrobe: '+actor['wardrobe'][wardrobe_index],
                'Performance: '+json.dumps(actor['performance'], ensure_ascii=False), 'Scene: '+scene,
                'Shot: '+shot, 'Emotion: '+emotion, 'Preserve all identity anchors across shots.']),
            'negative': '; '.join(actor['negative_constraints']),
            'status': 'prompt_only', 'limitation': 'Text anchors guide generation but do not guarantee visual consistency.'}

def reference_prompts(actor):
    return [prompt(actor, 'neutral gray studio background, consistent soft lighting', shot, 'neutral')
            for shot in ['front portrait', 'left profile portrait', 'right profile portrait', 'full body', 'close-up smiling', 'close-up concerned']]

def casting_book(actors, script='', title='RILIUM Casting Book'):
    validate_cast(actors)
    esc = lambda value: html.escape(str(value), quote=True)
    cards = []
    for actor in actors:
        rows = ''.join('<dt>'+esc(key)+'</dt><dd>'+esc(value)+'</dd>' for key, value in actor['identity'].items())
        prompts = reference_prompts(actor)
        cards.append('<article><div class="tag">ORIGINAL FICTIONAL ACTOR · '+esc(actor['id'])+'</div><h2>'+esc(actor['name'])+
                     '</h2><p>Age '+str(actor['age'])+' · Identity lock <code>'+identity_lock(actor)+'</code></p>'+
                     '<div class="placeholder">参考图未生成 / No images generated</div><dl>'+rows+'</dl><h3>Wardrobe / 服装</h3><ul>'+
                     ''.join('<li>'+esc(x)+'</li>' for x in actor['wardrobe'])+'</ul><h3>Performance / 表演档案</h3><dl>'+
                     ''.join('<dt>'+esc(k)+'</dt><dd>'+esc(v)+'</dd>' for k,v in actor['performance'].items())+
                     '</dl><h3>Continuity constraints / 一致性约束</h3><ul>'+''.join('<li>'+esc(x)+'</li>' for x in actor['negative_constraints'])+
                     '</ul><p>'+esc(actor['provenance'])+'</p><details><summary>6 reference prompts / 六视图与表情提示词</summary>'+
                     ''.join('<pre>'+esc(x['positive'])+'\nNegative: '+esc(x['negative'])+'</pre>' for x in prompts)+'</details></article>')
    analysis = '<h2>Script breakdown / 剧本分析</h2><pre>'+esc(json.dumps(analyze_script(script),ensure_ascii=False,indent=2))+'</pre>' if script.strip() else ''
    return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+esc(title)+'''</title><style>
body{font-family:system-ui,sans-serif;background:#f2efe9;color:#20272b;margin:0;padding:5vw;line-height:1.6;max-width:1050px}h1{font-size:42px}article{background:white;padding:32px;margin:28px 0;border-top:5px solid #237e72;break-inside:avoid}dt{font-weight:700}dd{margin:0 0 10px}.tag{color:#237e72;font-size:12px;letter-spacing:2px}.placeholder{padding:30px;border:1px dashed #999;color:#666}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}code{overflow-wrap:anywhere}@media print{body{padding:0;background:white}details{display:none}article{break-before:page}h1{font-size:30px}}</style><header><div class="tag">RILIUM STUDIOS / CAST v0.1</div><h1>'''+esc(title)+'</h1><p>Offline casting dossier · 原创虚构演员档案</p><p>状态：文字档案与提示词；未生成图像。视觉一致性需生成后人工审核。</p></header>'+''.join(cards)+analysis+'</html>'

def validate_project(project):
    """Validate a portable project before replacing the current workspace."""
    if type(project) is not dict:
        raise ValidationError('Project must be an object')
    required = {'format','version','name','script','actors','baseline','scene','shot','emotion'}
    if set(project) != required:
        raise ValidationError('Project fields are missing or unknown')
    if project['format'] != 'rilium-cast-project' or type(project['version']) is not int or project['version'] != 1:
        raise ValidationError('Unsupported project format/version')
    for key, maximum in [('name',200),('script',100000),('scene',5000),('shot',5000),('emotion',5000)]:
        value=project[key]
        if type(value) is not str or len(value)>maximum:
            raise ValidationError('Invalid project '+key)
    if not project['name'].strip():
        raise ValidationError('Project name is required')
    validate_cast(project['actors'])
    validate_cast(project['baseline'])
    return project
