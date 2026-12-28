import os
import sys

from argparse import ArgumentParser
from rich import print
from rich.progress import track
from typing import cast, Iterable, IO


EMOJI = {
	'🆔': 'id',
	'🆚': 'vs',
	'🅰️': 'a',
	'🅱️': 'b',
	'🆎': 'ab',
	'🆑': 'cl',
	'🅾️': 'o',
	'🆘': 'sos',
	'Ⓜ️': 'm',
	'🏧': 'atm',
	'🚾': 'wc',
	'🅿️': 'p',
	'ℹ️': 'i',
	'🔤': 'abc',
	'🆖': 'ng',
	'🆗': 'ok',
	'🆙': 'up',
	'🆒': 'cool',
	'🆕': 'new',
	'🆓': 'free',
	'❎': 'x',
	'📴': 'off',
	'✝️': 't',
	'♓️': 'h',
	'📴': 'off',
	'🔚': 'end',
	'🔙': 'back',
	'🔛': 'on',
	'🔝': 'top',
	'🔜': 'soon',
	'📧': 'e',
}


def err(
	*values: object,
	sep: str = ' ',
	end: str = '\n',
	file: IO[str] | None = sys.stderr,
	flush: bool = False,
) -> None:
	print(
		*values,
		sep=sep,
		end=end,
		file=file,
		flush=flush,
	)


def words(filename: str) -> list[str]:
	with open(filename, 'r') as f:
		return [''.join(c for c in x if c.isalpha()) for l in f.readlines() if (x:=l.strip().lower())]


def emojify(word: str) -> str | None:
	# Dynamic programming loop to assign emojis to text spans:
	# b[0] will be None iff the word is not representable;
	# otherwise, b[i] will contain the emoji to assign at index i
	n = len(word)
	b: list[None|tuple[str,str]] = [None for _ in range(n+1)]
	b[n] = ('', '')
	for i in range(n-1, -1, -1):
		for e, txt in EMOJI.items():
			if txt == word[i:i+len(txt)] and b[i+len(txt)]:
					b[i] = (e, txt)
					break

	if b[0] is None:
		return None

	# Follow the trail from b[0] to reconstruct valid
	# assignments for each span
	def _recon(idx: int = 0) -> Iterable[str]:
		while idx < len(word):
			e, txt = cast(tuple[str, str], b[idx]) # type guaranteed because of the algo
			idx += len(txt)
			yield e

	return ''.join(list(_recon()))


def main() -> None:
	ap = ArgumentParser()
	ap.add_argument(
		'infile',
		type=str,
		nargs='?',
		default='enable1.txt',
	)
	ap.add_argument(
		'outfile',
		type=str,
		nargs='?',
		default='emoji_words.csv',
	)
	ap.add_argument(
		'-p',
		'--print',
		action='store_true',
	)
	args = ap.parse_args()

	if not os.path.exists(args.infile):
		err(f"[light_coral]File [/light_coral]{args.infile}[light_coral] does not exist[/light_coral]")
		quit(1)

	with open(args.outfile, 'w+') as f:
		def out(
			s: str,
			add_newline: bool = True,
		) -> None:
			f.write(s + '\n'*add_newline)
			if args.print:
				print(s)

		out('word,emojis')
		for word in track(words(args.infile), description='Emojifying: '):
			if (x:=emojify(word)):
				out(f'{word},{x}')


if __name__ == '__main__':
	main()
