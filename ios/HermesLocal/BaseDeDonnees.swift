import Foundation
import SQLite3

struct ErreurSQLite: Error, LocalizedError {
    let statut: Int32
    let message: String

    init(statut: Int32, db: OpaquePointer?) {
        self.statut = statut
        self.message = db != nil ? String(cString: sqlite3_errmsg(db)) : "échec de liaison des arguments"
    }

    var errorDescription: String? { "SQLite [\(statut)] : \(message)" }
}

/// Valeur bindable dans une requête préparée SQLite.
protocol ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws
}

extension String: ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws {
        let statut = sqlite3_bind_text(stmt, index, self, -1, SQLITE_TRANSIENT)
        guard statut == SQLITE_OK else { throw ErreurSQLite(statut: statut, db: nil) }
    }
}

extension Int: ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws {
        let statut = sqlite3_bind_int64(stmt, index, Int64(self))
        guard statut == SQLITE_OK else { throw ErreurSQLite(statut: statut, db: nil) }
    }
}

extension Int64: ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws {
        let statut = sqlite3_bind_int64(stmt, index, self)
        guard statut == SQLITE_OK else { throw ErreurSQLite(statut: statut, db: nil) }
    }
}

extension Double: ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws {
        let statut = sqlite3_bind_double(stmt, index, self)
        guard statut == SQLITE_OK else { throw ErreurSQLite(statut: statut, db: nil) }
    }
}

extension Data: ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws {
        let statut = withUnsafeBytes { tampon in
            sqlite3_bind_blob(stmt, index, tampon.baseAddress, Int32(tampon.count), SQLITE_TRANSIENT)
        }
        guard statut == SQLITE_OK else { throw ErreurSQLite(statut: statut, db: nil) }
    }
}

extension Optional: ValeurSQLite where Wrapped: ValeurSQLite {
    func lier(stmt: OpaquePointer?, index: Int32) throws {
        switch self {
        case .none: sqlite3_bind_null(stmt, index)
        case .some(let valeur): try valeur.lier(stmt: stmt, index: index)
        }
    }
}

func colonneTexte(_ stmt: OpaquePointer?, _ index: Int32) -> String? {
    guard sqlite3_column_type(stmt, index) != SQLITE_NULL else { return nil }
    guard let c = sqlite3_column_text(stmt, index) else { return nil }
    return String(cString: c)
}

func colonneEntier(_ stmt: OpaquePointer?, _ index: Int32) -> Int64 {
    sqlite3_column_int64(stmt, index)
}

/// Wrapper minimal autour de SQLite3 (bibliothèque système iOS, aucune dépendance tierce).
final class BaseDeDonnees {
    private var db: OpaquePointer?

    init(url: URL) throws {
        var handle: OpaquePointer?
        let statut = sqlite3_open_v2(url.path, &handle,
                                     SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE | SQLITE_OPEN_FULLMUTEX,
                                     nil)
        guard statut == SQLITE_OK, let h = handle else {
            let erreur = ErreurSQLite(statut: statut, db: handle)
            sqlite3_close(handle)
            throw erreur
        }
        self.db = h
        try executerScript("PRAGMA journal_mode=WAL")
        try executerScript("PRAGMA foreign_keys=ON")
        try creerSchema()
    }

    /// Base en mémoire (tests unitaires).
    convenience init(memoire: Bool) throws {
        try self.init(url: URL(fileURLWithPath: ":memory:"))
    }

    deinit { sqlite3_close(db) }

    var dernierIdInsert: Int64 { sqlite3_last_insert_rowid(db) }

    func executerScript(_ sql: String) throws {
        var messageErreur: UnsafeMutablePointer<CChar>?
        let statut = sqlite3_exec(db, sql, nil, nil, &messageErreur)
        if statut != SQLITE_OK {
            if let messageErreur { sqlite3_free(messageErreur) }
            throw ErreurSQLite(statut: statut, db: db)
        }
    }

    @discardableResult
    func executer(_ sql: String, _ args: [ValeurSQLite] = []) throws -> Int32 {
        var stmt: OpaquePointer?
        guard sqlite3_prepare_v2(db, sql, -1, &stmt, nil) == SQLITE_OK else {
            throw ErreurSQLite(statut: sqlite3_errcode(db), db: db)
        }
        defer { sqlite3_finalize(stmt) }
        try lierArguments(stmt: stmt, args: args)
        let statut = sqlite3_step(stmt)
        guard statut == SQLITE_DONE || statut == SQLITE_ROW else {
            throw ErreurSQLite(statut: statut, db: db)
        }
        return sqlite3_changes(db)
    }

    func lignes<T>(_ sql: String, _ args: [ValeurSQLite] = [], _ transformer: (OpaquePointer) throws -> T) throws -> [T] {
        var stmt: OpaquePointer?
        guard sqlite3_prepare_v2(db, sql, -1, &stmt, nil) == SQLITE_OK else {
            throw ErreurSQLite(statut: sqlite3_errcode(db), db: db)
        }
        defer { sqlite3_finalize(stmt) }
        try lierArguments(stmt: stmt, args: args)
        var resultat: [T] = []
        while true {
            let statut = sqlite3_step(stmt)
            if statut == SQLITE_ROW {
                resultat.append(try transformer(stmt!))
            } else if statut == SQLITE_DONE {
                break
            } else {
                throw ErreurSQLite(statut: statut, db: db)
            }
        }
        return resultat
    }

    private func lierArguments(stmt: OpaquePointer?, args: [ValeurSQLite]) throws {
        for (index, arg) in args.enumerated() {
            try arg.lier(stmt: stmt, index: Int32(index + 1))
        }
    }

    private func creerSchema() throws {
        try executerScript("""
        CREATE TABLE IF NOT EXISTS taches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            espace TEXT NOT NULL CHECK (espace IN ('pro','prive')),
            statut TEXT NOT NULL DEFAULT 'a_faire',
            priorite TEXT NOT NULL DEFAULT 'moyenne',
            echeance TEXT,
            cree_le TEXT NOT NULL DEFAULT (datetime('now')),
            donnees TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            espace TEXT NOT NULL CHECK (espace IN ('pro','prive')),
            cree_le TEXT NOT NULL DEFAULT (datetime('now')),
            modifie_le TEXT NOT NULL DEFAULT (datetime('now')),
            donnees TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS agenda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            espace TEXT NOT NULL CHECK (espace IN ('pro','prive')),
            debut TEXT NOT NULL DEFAULT '',
            donnees TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS kb_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            espace TEXT NOT NULL CHECK (espace IN ('pro','prive')),
            source TEXT NOT NULL DEFAULT '',
            cree_le TEXT NOT NULL DEFAULT (datetime('now')),
            donnees TEXT NOT NULL
        );
        CREATE VIRTUAL TABLE IF NOT EXISTS kb_fts USING fts5(titre, contenu, espace);
        CREATE TABLE IF NOT EXISTS coffre (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cree_le TEXT NOT NULL DEFAULT (datetime('now')),
            donnees TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS reglages (
            cle TEXT PRIMARY KEY,
            valeur TEXT NOT NULL
        );
        """)
    }
}
