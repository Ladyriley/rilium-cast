import argparse
import json
from pathlib import Path
from .core import ROOT, validate_cast, analyze_script, prompt, reference_prompts, casting_book, compare_identity

def main():
    parser = argparse.ArgumentParser(description='RILIUM Cast — offline fictional casting tools')
    sub = parser.add_subparsers(dest='command', required=True)
    serve = sub.add_parser('serve'); serve.add_argument('--port', type=int, default=8765)
    demo = sub.add_parser('demo'); demo.add_argument('--out', default='demo-output')
    analyze = sub.add_parser('analyze'); analyze.add_argument('script')
    valid = sub.add_parser('validate'); valid.add_argument('cast')
    book = sub.add_parser('book'); book.add_argument('cast'); book.add_argument('--script'); book.add_argument('--out', required=True)
    shot = sub.add_parser('prompt'); shot.add_argument('cast'); shot.add_argument('--actor', required=True); shot.add_argument('--scene', required=True); shot.add_argument('--shot', default='medium shot'); shot.add_argument('--emotion', default='calm'); shot.add_argument('--wardrobe', type=int, default=0)
    diff = sub.add_parser('compare'); diff.add_argument('baseline'); diff.add_argument('candidate')
    args = parser.parse_args()
    read_json = lambda path: json.loads(Path(path).read_text(encoding='utf-8'))
    emit = lambda obj: print(json.dumps(obj, ensure_ascii=False, indent=2))
    if args.command == 'serve':
        from .web import serve as start
        start(args.port)
    elif args.command == 'analyze': emit(analyze_script(Path(args.script).read_text(encoding='utf-8')))
    elif args.command == 'validate':
        actors = validate_cast(read_json(args.cast)); emit({'valid': True, 'actors': len(actors)})
    elif args.command == 'compare': emit(compare_identity(read_json(args.baseline), read_json(args.candidate)))
    elif args.command == 'prompt':
        actors = validate_cast(read_json(args.cast))
        actor = next((x for x in actors if x['id'] == args.actor), None)
        if actor is None: parser.error('Unknown actor id')
        emit(prompt(actor, args.scene, args.shot, args.emotion, args.wardrobe))
    elif args.command == 'book':
        actors = validate_cast(read_json(args.cast))
        script = Path(args.script).read_text(encoding='utf-8') if args.script else ''
        Path(args.out).write_text(casting_book(actors,script), encoding='utf-8')
        print('Exported ' + args.out)
    elif args.command == 'demo':
        out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
        actors = validate_cast(read_json(ROOT/'examples/actors.json'))
        script = (ROOT/'examples/script.txt').read_text(encoding='utf-8')
        data = {'analysis.json': analyze_script(script), 'reference-prompts.json': {a['id']:reference_prompts(a) for a in actors},
                'shot-prompts.json': [prompt(a, '雨夜的旧收音机修理店', 'cinematic medium shot', 'curious') for a in actors]}
        for name,value in data.items(): (out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (out/'casting-book.html').write_text(casting_book(actors,script),encoding='utf-8')
        print('Demo exported to ' + str(out.resolve()))

if __name__ == '__main__':
    try: main()
    except (ValueError, OSError) as exc:
        raise SystemExit('Error: ' + str(exc))
