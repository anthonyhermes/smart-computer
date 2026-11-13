import Foundation

/// Accès aux données. Toute donnée de l'espace **privé** est chiffrée (AES-256-GCM)
/// avant d'être écrite en base ; elle n'est déchiffrée qu'en mémoire, à la lecture.
/// L'index plein texte FTS5 n'existe que pour l'espace **pro** : aucun contenu privé
/// n'est jamais indexé en clair.
final class Depot {
    let base: BaseDeDonnees
    let chiffrement: CoffreChiffrement

    init(base: BaseDeDonnees, chiffrement: CoffreChiffrement = .partage) {
        self.base = base
        self.chiffrement = chiffrement
    }

    // MARK: - Chiffrement conditionnel par espace

    private func encoder<T: Codable>(_ objet: T, espace: Espace) throws -> String {
        let json = try JSONEncoder().encode(objet)
        guard let texte = String(data: json, encoding: .utf8) else { throw ErreurChiffrement.donneesInvalides }
        return espace == .prive ? try chiffrement.scellerTexte(texte) : texte
    }

    private func decoder<T: Codable>(_ texte: String, espace: Espace, type: T.Type) throws -> T {
        let clair = espace == .prive ? try chiffrement.ouvrirTexte(texte) : texte
        guard let data = clair.data(using: .utf8) else { throw ErreurChiffrement.donneesInvalides }
        return try JSONDecoder().decode(T.self, from: data)
    }

    // MARK: - Tâches

    func ajouterTache(espace: Espace, titre: String, detail: String,
                      priorite: PrioriteTache, echeance: String?) throws -> Int64 {
        let donnees = try encoder(DonneesTache(titre: titre, detail: detail), espace: espace)
        try base.executer(
            "INSERT INTO taches (espace, statut, priorite, echeance, donnees) VALUES (?,?,?,?,?)",
            [espace.rawValue, StatutTache.aFaire.rawValue, priorite.rawValue, echeance, donnees])
        return base.dernierIdInsert
    }

    func listerTaches(espace: Espace) throws -> [LigneTache] {
        try base.lignes(
            "SELECT id, espace, statut, priorite, echeance, cree_le, donnees FROM taches WHERE espace=? ORDER BY id DESC",
            [espace.rawValue]) { stmt in
            let espaceLigne = Espace(rawValue: colonneTexte(stmt, 1) ?? "") ?? .pro
            let statut = StatutTache(rawValue: colonneTexte(stmt, 2) ?? "") ?? .aFaire
            let priorite = PrioriteTache(rawValue: colonneTexte(stmt, 3) ?? "") ?? .moyenne
            let d = try decoder(colonneTexte(stmt, 6) ?? "", espace: espaceLigne, type: DonneesTache.self)
            return LigneTache(id: colonneEntier(stmt, 0), espace: espaceLigne, statut: statut,
                              priorite: priorite, echeance: colonneTexte(stmt, 4),
                              creeLe: colonneTexte(stmt, 5) ?? "", titre: d.titre, detail: d.detail)
        }
    }

    func definirStatutTache(id: Int64, statut: StatutTache) throws {
        try base.executer("UPDATE taches SET statut=? WHERE id=?", [statut.rawValue, id])
    }

    func supprimerTache(id: Int64) throws {
        try base.executer("DELETE FROM taches WHERE id=?", [id])
    }

    // MARK: - Notes

    func ajouterNote(espace: Espace, titre: String, contenu: String) throws -> Int64 {
        let donnees = try encoder(DonneesNote(titre: titre, contenu: contenu), espace: espace)
        try base.executer("INSERT INTO notes (espace, donnees) VALUES (?,?)", [espace.rawValue, donnees])
        return base.dernierIdInsert
    }

    func listerNotes(espace: Espace) throws -> [LigneNote] {
        try base.lignes(
            "SELECT id, espace, cree_le, modifie_le, donnees FROM notes WHERE espace=? ORDER BY modifie_le DESC",
            [espace.rawValue]) { stmt in
            let espaceLigne = Espace(rawValue: colonneTexte(stmt, 1) ?? "") ?? .pro
            let d = try decoder(colonneTexte(stmt, 4) ?? "", espace: espaceLigne, type: DonneesNote.self)
            return LigneNote(id: colonneEntier(stmt, 0), espace: espaceLigne,
                             creeLe: colonneTexte(stmt, 2) ?? "", modifieLe: colonneTexte(stmt, 3) ?? "",
                             titre: d.titre, contenu: d.contenu)
        }
    }

    func modifierNote(id: Int64, espace: Espace, titre: String, contenu: String) throws {
        let donnees = try encoder(DonneesNote(titre: titre, contenu: contenu), espace: espace)
        try base.executer(
            "UPDATE notes SET donnees=?, modifie_le=datetime('now') WHERE id=?",
            [donnees, id])
    }

    func supprimerNote(id: Int64) throws {
        try base.executer("DELETE FROM notes WHERE id=?", [id])
    }

    // MARK: - Agenda

    func ajouterEvenement(espace: Espace, titre: String, debut: String,
                          fin: String?, lieu: String, note: String) throws -> Int64 {
        let donnees = try encoder(DonneesEvenement(titre: titre, debut: debut, fin: fin, lieu: lieu, note: note),
                                  espace: espace)
        try base.executer("INSERT INTO agenda (espace, debut, donnees) VALUES (?,?,?)",
                          [espace.rawValue, debut, donnees])
        return base.dernierIdInsert
    }

    func listerEvenements(espace: Espace) throws -> [LigneEvenement] {
        try base.lignes(
            "SELECT id, espace, debut, donnees FROM agenda WHERE espace=? ORDER BY debut",
            [espace.rawValue]) { stmt in
            let espaceLigne = Espace(rawValue: colonneTexte(stmt, 1) ?? "") ?? .pro
            let d = try decoder(colonneTexte(stmt, 3) ?? "", espace: espaceLigne, type: DonneesEvenement.self)
            return LigneEvenement(id: colonneEntier(stmt, 0), espace: espaceLigne, titre: d.titre,
                                  debut: d.debut, fin: d.fin, lieu: d.lieu, note: d.note)
        }
    }

    func supprimerEvenement(id: Int64) throws {
        try base.executer("DELETE FROM agenda WHERE id=?", [id])
    }

    // MARK: - Base de connaissances (FTS5 pour le pro uniquement)

    func ajouterDocumentKB(espace: Espace, titre: String, contenu: String, source: String) throws -> Int64 {
        let donnees = try encoder(DonneesDocumentKB(titre: titre, contenu: contenu), espace: espace)
        try base.executer("INSERT INTO kb_documents (espace, source, donnees) VALUES (?,?,?)",
                          [espace.rawValue, source, donnees])
        let id = base.dernierIdInsert
        if espace == .pro {
            try base.executer("INSERT INTO kb_fts(rowid, titre, contenu, espace) VALUES (?,?,?,?)",
                              [id, titre, contenu, espace.rawValue])
        }
        return id
    }

    private func ligneDocument(stmt: OpaquePointer) throws -> LigneDocumentKB {
        let espace = Espace(rawValue: colonneTexte(stmt, 1) ?? "") ?? .pro
        let d = try decoder(colonneTexte(stmt, 4) ?? "", espace: espace, type: DonneesDocumentKB.self)
        return LigneDocumentKB(id: colonneEntier(stmt, 0), espace: espace,
                               source: colonneTexte(stmt, 2) ?? "", creeLe: colonneTexte(stmt, 3) ?? "",
                               titre: d.titre, contenu: d.contenu)
    }

    func rechercherDocuments(terme: String, espace: Espace) throws -> [LigneDocumentKB] {
        let termeNettoye = terme.trimmingCharacters(in: .whitespacesAndNewlines)
        if espace == .pro && !termeNettoye.isEmpty {
            let requeteFts = termeNettoye.split(separator: " ")
                .map { "\"\($0)\"*" }
                .joined(separator: " AND ")
            return try base.lignes("""
                SELECT d.id, d.espace, d.source, d.cree_le, d.donnees
                FROM kb_documents d JOIN kb_fts f ON f.rowid = d.id
                WHERE kb_fts MATCH ? AND d.espace = ?
                ORDER BY rank
                """, [requeteFts, espace.rawValue]) { try ligneDocument(stmt: $0) }
        }
        let tous = try base.lignes(
            "SELECT id, espace, source, cree_le, donnees FROM kb_documents WHERE espace=? ORDER BY id DESC",
            [espace.rawValue]) { try ligneDocument(stmt: $0) }
        if termeNettoye.isEmpty { return tous }
        let filtre = termeNettoye.lowercased()
        return tous.filter { $0.titre.lowercased().contains(filtre) || $0.contenu.lowercased().contains(filtre) }
    }

    func supprimerDocumentKB(id: Int64) throws {
        try base.executer("DELETE FROM kb_fts WHERE rowid=?", [id])
        try base.executer("DELETE FROM kb_documents WHERE id=?", [id])
    }

    // MARK: - Coffre (toujours chiffré, quel que soit l'espace)

    func ajouterEntreeCoffre(service: String, identifiant: String, motDePasse: String, note: String) throws -> Int64 {
        let objet = DonneesCoffre(service: service, identifiant: identifiant, motDePasse: motDePasse, note: note)
        let json = try JSONEncoder().encode(objet)
        guard let texte = String(data: json, encoding: .utf8) else { throw ErreurChiffrement.donneesInvalides }
        let chiffre = try chiffrement.scellerTexte(texte)
        try base.executer("INSERT INTO coffre (donnees) VALUES (?)", [chiffre])
        return base.dernierIdInsert
    }

    func listerCoffre() throws -> [EntreeCoffre] {
        try base.lignes("SELECT id, donnees FROM coffre ORDER BY id DESC") { stmt in
            let clair = try chiffrement.ouvrirTexte(colonneTexte(stmt, 1) ?? "")
            guard let data = clair.data(using: .utf8) else { throw ErreurChiffrement.donneesInvalides }
            let d = try JSONDecoder().decode(DonneesCoffre.self, from: data)
            return EntreeCoffre(id: colonneEntier(stmt, 0), service: d.service,
                                identifiant: d.identifiant, motDePasse: d.motDePasse, note: d.note)
        }
    }

    func supprimerEntreeCoffre(id: Int64) throws {
        try base.executer("DELETE FROM coffre WHERE id=?", [id])
    }

    // MARK: - Statistiques

    func compteur(_ table: String, espace: Espace? = nil) throws -> Int {
        if let espace {
            return try base.lignes("SELECT COUNT(*) FROM \(table) WHERE espace=?", [espace.rawValue]) {
                Int(colonneEntier($0, 0))
            }.first ?? 0
        }
        return try base.lignes("SELECT COUNT(*) FROM \(table)") {
            Int(colonneEntier($0, 0))
        }.first ?? 0
    }

    // MARK: - Export / import chiffré (.hlbak)

    /// Exporte toutes les tables brutes (déjà chiffrées pour le privé) puis scelle
    /// l'ensemble en AES-256-GCM : le fichier `.hlbak` exporté ne contient aucun clair.
    func exporter() throws -> Data {
        let formateur = ISO8601DateFormatter()
        let taches: [LigneBrute] = try base.lignes(
            "SELECT espace, statut, priorite, echeance, cree_le, donnees FROM taches ORDER BY id") {
            LigneBrute(espace: colonneTexte($0, 0) ?? "", statut: colonneTexte($0, 1),
                       priorite: colonneTexte($0, 2), echeance: colonneTexte($0, 3),
                       creeLe: colonneTexte($0, 4), donnees: colonneTexte($0, 5) ?? "")
        }
        let notes: [LigneBrute] = try base.lignes(
            "SELECT espace, cree_le, modifie_le, donnees FROM notes ORDER BY id") {
            LigneBrute(espace: colonneTexte($0, 0) ?? "", creeLe: colonneTexte($0, 1),
                       modifieLe: colonneTexte($0, 2), donnees: colonneTexte($0, 3) ?? "")
        }
        let agenda: [LigneBrute] = try base.lignes(
            "SELECT espace, debut, donnees FROM agenda ORDER BY id") {
            LigneBrute(espace: colonneTexte($0, 0) ?? "", debut: colonneTexte($0, 1),
                       donnees: colonneTexte($0, 2) ?? "")
        }
        let kb: [LigneBrute] = try base.lignes(
            "SELECT espace, source, cree_le, donnees FROM kb_documents ORDER BY id") {
            LigneBrute(espace: colonneTexte($0, 0) ?? "", source: colonneTexte($0, 1),
                       creeLe: colonneTexte($0, 2), donnees: colonneTexte($0, 3) ?? "")
        }
        let coffre: [LigneBrute] = try base.lignes(
            "SELECT cree_le, donnees FROM coffre ORDER BY id") {
            LigneBrute(espace: "", creeLe: colonneTexte($0, 0), donnees: colonneTexte($0, 1) ?? "")
        }
        let export = ExportHermes(version: 1, exporteLe: formateur.string(from: Date()),
                                  taches: taches, notes: notes, agenda: agenda, kb: kb, coffre: coffre)
        let json = try JSONEncoder().encode(export)
        return try chiffrement.sceller(json)
    }

    /// Remplace tout le contenu local par celui d'un export `.hlbak` déchiffré.
    func importer(_ data: Data) throws {
        let clair = try chiffrement.ouvrir(data)
        let export = try JSONDecoder().decode(ExportHermes.self, from: clair)
        guard export.version == 1 else {
            throw ErreurChiffrement.donneesInvalides
        }
        for table in ["taches", "notes", "agenda", "kb_documents", "coffre"] {
            try base.executer("DELETE FROM \(table)")
        }
        try base.executer("DELETE FROM kb_fts")
        for l in export.taches {
            try base.executer(
                "INSERT INTO taches (espace, statut, priorite, echeance, cree_le, donnees) VALUES (?,?,?,?,?,?)",
                [l.espace, l.statut ?? "a_faire", l.priorite ?? "moyenne", l.echeance, l.creeLe ?? "", l.donnees])
        }
        for l in export.notes {
            try base.executer(
                "INSERT INTO notes (espace, cree_le, modifie_le, donnees) VALUES (?,?,?,?)",
                [l.espace, l.creeLe ?? "", l.modifieLe ?? "", l.donnees])
        }
        for l in export.agenda {
            try base.executer(
                "INSERT INTO agenda (espace, debut, donnees) VALUES (?,?,?)",
                [l.espace, l.debut ?? "", l.donnees])
        }
        for l in export.kb {
            try base.executer(
                "INSERT INTO kb_documents (espace, source, cree_le, donnees) VALUES (?,?,?,?)",
                [l.espace, l.source ?? "", l.creeLe ?? "", l.donnees])
            if l.espace == Espace.pro.rawValue {
                let id = base.dernierIdInsert
                guard let data = l.donnees.data(using: .utf8) else { throw ErreurChiffrement.donneesInvalides }
                let d = try JSONDecoder().decode(DonneesDocumentKB.self, from: data)
                try base.executer("INSERT INTO kb_fts(rowid, titre, contenu, espace) VALUES (?,?,?,?)",
                                  [id, d.titre, d.contenu, l.espace])
            }
        }
        for l in export.coffre {
            try base.executer(
                "INSERT INTO coffre (cree_le, donnees) VALUES (?,?)",
                [l.creeLe ?? "", l.donnees])
        }
    }

    func effacerTout() throws {
        for table in ["taches", "notes", "agenda", "kb_documents", "coffre"] {
            try base.executer("DELETE FROM \(table)")
        }
        try base.executer("DELETE FROM kb_fts")
    }
}
