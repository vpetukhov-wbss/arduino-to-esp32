# Как се обновява курсът / Rebuilding the course

Редактирай `book/{start,uno,esp,host,lab}.txt`. Двата езика в един ред са разделени с ` § `. Таблиците са в `data.py`, а схемите в `maps.py`. При промяна на скеч обнови числата за компилацията и пусни отново генератора. Редакциите направо в `docs` се презаписват.

Edit the five source texts in this directory. A space, the § character and another space separate translations. Tables live in `data.py` and figures in `maps.py`. Recheck binary sizes after firmware changes. The generator replaces the generated chapters under `docs`.

Run from the root with Python 3.10+ and Bash / Изпълни от основната папка с Python 3.10+ и Bash.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r book/requirements.txt
python book/build.py
python tests/materials.py
```

Use the checked board and library versions to compile, then run the PC tests. Stop the demo before the last command. / Използвай проверените версии. Спри демото преди последната команда.

```sh
bash tools/install.sh
bash tools/build.sh
g++ -std=c++17 -Itests/stubs tests/sim.cpp -o /tmp/uno-sim
/tmp/uno-sim
python3 tests/test_logger.py
python3 tests/dashboard.py
```

The embedded fonts are distributed with their notices in [fonts](fonts/). [Image sources](../CREDITS.md). The workbook and sketches are developed independently of the listed vendors. No general reuse licence has been selected for the course itself.

Шрифтовете са с приложени лицензи в [fonts](fonts/). [Източници на снимките](../CREDITS.md). Курсът е независим от посочените производители. За авторските материали не е избран общ лиценз за повторна употреба.
