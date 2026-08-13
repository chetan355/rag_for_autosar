import apsw
import sqlite_vec

def get_connection(db_path):
    conn = apsw.Connection(db_path)
    cursor = conn.cursor()
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("PRAGMA journal_mode = WAL")
    return cursor,conn

def init_schema(cursor,conn):
    cursor.execute(""" 
    CREATE TABLE IF NOT EXISTS components(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arxml_path TEXT UNIQUE NOT NULL,
        short_name TEXT NOT NULL,
        category TEXT NOT NULL,
        content_hash TEXT NOT NULL,
        raw_xml TEXT,
        source_file TEXT,
        deleted_at TEXT
    );
    CREATE TABLE IF NOT EXISTS interfaces(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arxml_path TEXT UNIQUE NOT NULL,
        short_name TEXT NOT NULL,
        interface_type TEXT NOT NULL,
        content_hash TEXT,
        source_file TEXT,
        deleted_at TEXT
    );
    CREATE TABLE IF NOT EXISTS ports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        component_id INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
        arxml_path TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        kind TEXT NOT NULL,
        interface_id INTEGER NOT NULL REFERENCES interfaces(id)
    );
    CREATE TABLE IF NOT EXISTS data_elements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        interface_id INTEGER NOT NULL REFERENCES interfaces(id) ON DELETE CASCADE,
        name TEXT NOT NULL,
        data_type TEXT
    );
    CREATE TABLE IF NOT EXISTS operations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        interface_id INTEGER NOT NULL REFERENCES interfaces(id) ON DELETE CASCADE,
        name TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS operation_arguments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        operation_id INTEGER NOT NULL REFERENCES operations(id) ON DELETE CASCADE,
        name TEXT NOT NULL,
        direction NOT NULL,
        data_type TEXT
    );
    CREATE TABLE IF NOT EXISTS connectors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        composition_path TEXT NOT NULL,
        provider_port_id INTEGER REFERENCES ports(id),
        requester_port_id INTEGER REFERENCES ports(id),
        type TEXT
    );    
    """)

    cursor.execute("""
    CREATE VIRTUAL TABLE IF NOT EXISTS embeddings USING vec0(
        ref_id INTEGER PRIMARY KEY,
        embedding FLOAT[384]
    )
     """)
