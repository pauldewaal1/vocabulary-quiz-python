#!/usr/bin/env python3
"""
Import words into vocabulary.db from a text file or directly.

Usage:
    python import_words.py                    # Import from new_words.txt
    python import_words.py words.txt          # Import from custom file
    python import_words.py --list             # List all words in DB
    python import_words.py --clear            # Clear all words (careful!)

File format (one word per line):
    english | deutsch | [pronunciation]

Example:
    apple | der Apfel | [ˈæpl]
    to guess | raten; erraten | [ɡes]
"""

import sqlite3
import sys
import os
import re

DATABASE = os.environ.get('DATABASE_PATH', 'vocabulary.db')


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def list_words():
    """List all words in the database."""
    conn = get_db()
    words = conn.execute('SELECT id, en, de, pron FROM words ORDER BY id').fetchall()
    conn.close()
    
    print(f"\n{'ID':>4}  {'English':<30}  {'Deutsch':<30}  Pronunciation")
    print("-" * 100)
    for w in words:
        print(f"{w['id']:>4}  {w['en']:<30}  {w['de']:<30}  {w['pron']}")
    print(f"\nTotal: {len(words)} words")


def clear_words():
    """Clear all words from the database."""
    confirm = input("Are you sure you want to delete ALL words? (yes/no): ")
    if confirm.lower() == 'yes':
        conn = get_db()
        conn.execute('DELETE FROM words')
        conn.commit()
        conn.close()
        print("All words deleted.")
    else:
        print("Cancelled.")


def parse_line(line):
    """Parse a line in format: english | deutsch | [pron]"""
    line = line.strip()
    if not line or line.startswith('#'):
        return None
    
    parts = [p.strip() for p in line.split('|')]
    if len(parts) < 2:
        return None
    
    en = parts[0]
    de = parts[1]
    pron = parts[2] if len(parts) > 2 else ''
    
    return (en, de, pron)


def import_from_file(filename):
    """Import words from a text file."""
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        return
    
    conn = get_db()
    imported = 0
    skipped = 0
    
    with open(filename, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            result = parse_line(line)
            if result is None:
                continue
            
            en, de, pron = result
            
            # Check for duplicates
            existing = conn.execute(
                'SELECT id FROM words WHERE en = ?', (en,)
            ).fetchone()
            
            if existing:
                print(f"  Skipped (duplicate): {en}")
                skipped += 1
                continue
            
            conn.execute(
                'INSERT INTO words (en, de, pron) VALUES (?, ?, ?)',
                (en, de, pron)
            )
            imported += 1
            print(f"  Added: {en} → {de}")
    
    conn.commit()
    conn.close()
    
    print(f"\nImported: {imported}, Skipped: {skipped}")


def import_words(words_list):
    """Import a list of (en, de, pron) tuples."""
    conn = get_db()
    imported = 0
    skipped = 0
    
    for en, de, pron in words_list:
        # Check for duplicates
        existing = conn.execute(
            'SELECT id FROM words WHERE en = ?', (en,)
        ).fetchone()
        
        if existing:
            print(f"  Skipped (duplicate): {en}")
            skipped += 1
            continue
        
        conn.execute(
            'INSERT INTO words (en, de, pron) VALUES (?, ?, ?)',
            (en, de, pron)
        )
        imported += 1
        print(f"  Added: {en} → {de}")
    
    conn.commit()
    conn.close()
    
    print(f"\nImported: {imported}, Skipped: {skipped}")


# New words to import
NEW_WORDS = [
    ("against", "gegen", "[əˈɡenst]"),
    ("to buy", "kaufen", "[baɪ]"),
    ("to give", "geben", "[ɡɪv]"),
    ("information (about/on)", "die Information(en) (über)", "[ˌɪnfəˈmeɪʃn]"),
    ("concert", "das Konzert", "[ˈkɒnsət]"),
    ("exam", "die Prüfung", "[ɪɡˈzæm]"),
    ("loud", "laut", "[laʊd]"),
    ("I'm finished", "Ich bin fertig", "[ˈfɪnɪʃt]"),
    ("polite", "höflich", "[pəˈlaɪt]"),
    ("scene", "die Szene", "[siːn]"),
    ("Excuse me", "Entschuldigung", "[ɪkˈskjuːz miː]"),
    ("next week", "nächste Woche", "[nekst wiːk]"),
    ("these", "diese; die (hier)", "[ðiːz]"),
    ("classmate", "der Mitschüler; die Mitschülerin", "[ˈklɑːsmeɪt]"),
    ("a kind of", "eine Art (von)", "[kaɪnd]"),
    ("fact", "die Tatsache; der Fakt", "[fækt]"),
    ("clear", "klar; deutlich", "[klɪə]"),
    ("to guess", "raten; erraten", "[ɡes]"),
    ("different (from)", "verschieden; anders (als)", "[ˈdɪfrənt]"),
    ("second", "zweite(r, s)", "[ˈsekənd]"),
    ("apple", "der Apfel", "[ˈæpl]"),
    ("café", "das Café", "[ˈkæfeɪ]"),
    ("to shout", "schreien; rufen", "[ʃaʊt]"),
    ("to put your hand up", "sich melden", "[pʊt]"),
    ("which", "welche(r, s)", "[wɪtʃ]"),
    ("he doesn't have", "er hat kein", "[ˈdʌznt]"),
    ("to get up", "aufstehen", "[ɡet ʌp]"),
    ("to hurt", "verletzen", "[hɜːt]"),
    ("them", "sie; ihnen", "[ðem]"),
    ("activity", "die Aktivität", "[ækˈtɪvəti]"),
    ("percent", "das Prozent", "[pəˈsent]"),
    ("full", "voll", "[fʊl]"),
    ("part", "der Teil", "[pɑːt]"),
]


if __name__ == '__main__':
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == '--list':
            list_words()
        elif arg == '--clear':
            clear_words()
        elif arg.endswith('.txt'):
            import_from_file(arg)
        else:
            print(__doc__)
    else:
        # Import the new words defined above
        print("Importing new words...")
        import_words(NEW_WORDS)
