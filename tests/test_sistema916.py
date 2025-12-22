import json
from pathlib import Path
import pytest

from sistema916 import Sistema916


def test_name_and_memory(tmp_path):
    bot = Sistema916(storage_dir=tmp_path)
    assert bot.memory['name'] is None
    r = bot.respond('mi nombre es TestUser')
    assert 'Recordaré' in r or 'Acknowledged' in r
    bot2 = Sistema916(storage_dir=tmp_path)
    assert bot2.memory['name'] == 'TestUser'


def test_add_knowledge_and_query(tmp_path):
    bot = Sistema916(storage_dir=tmp_path)
    bot.respond('aprende que gravedad: atracción entre masas')
    r = bot.respond('qué sabes sobre gravedad')
    assert 'atracción' in r


def test_read_file_indexes_lines(tmp_path):
    p = tmp_path / 'sample.txt'
    p.write_text('line1\nline2\n')
    bot = Sistema916(storage_dir=tmp_path)
    r = bot.respond(f'lee archivo {p}')
    assert 'Leídas' in r or 'Read' in r
    assert any('From sample.txt' in n['text'] for n in bot.memory['notes'])
