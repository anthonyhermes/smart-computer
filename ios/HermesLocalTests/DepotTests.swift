import XCTest
import SQLite3
@testable import HermesLocal

final class DepotTests: XCTestCase {
    var depot: Depot!

    override func setUpWithError() throws {
        depot = Depot(base: try BaseDeDonnees(memoire: true))
    }

    func testTacheProLisibleEtPriveChiffreeAuRepos() throws {
        _ = try depot.ajouterTache(espace: .pro, titre: "Rapport", detail: "rédiger", priorite: .haute, echeance: nil)
        _ = try depot.ajouterTache(espace: .prive, titre: "SecretAlpha", detail: "détails privés", priorite: .basse, echeance: nil)

        XCTAssertEqual(try depot.listerTaches(espace: .pro).first?.titre, "Rapport")
        XCTAssertEqual(try depot.listerTaches(espace: .prive).first?.titre, "SecretAlpha")

        let brut: [String] = try depot.base.lignes("SELECT donnees FROM taches WHERE espace='prive'") {
            String(cString: sqlite3_column_text($0, 0))
        }
        XCTAssertEqual(brut.count, 1)
        XCTAssertFalse(brut[0].contains("SecretAlpha"), "le clair ne doit pas être stocké pour l'espace privé")
    }

    func testStatutEtSuppressionTache() throws {
        let id = try depot.ajouterTache(espace: .pro, titre: "T", detail: "", priorite: .moyenne, echeance: nil)
        try depot.definirStatutTache(id: id, statut: .faite)
        XCTAssertEqual(try depot.listerTaches(espace: .pro).first?.statut, .faite)
        try depot.supprimerTache(id: id)
        XCTAssertTrue(try depot.listerTaches(espace: .pro).isEmpty)
    }

    func testRechercheKBProViaFTS() throws {
        _ = try depot.ajouterDocumentKB(espace: .pro, titre: "Contrat", contenu: "clause de confidentialité", source: "pdf")
        let res = try depot.rechercherDocuments(terme: "confidentialité", espace: .pro)
        XCTAssertEqual(res.count, 1)
        XCTAssertEqual(res[0].titre, "Contrat")
    }

    func testEspacePriveJamaisIndexeEnClair() throws {
        _ = try depot.ajouterDocumentKB(espace: .prive, titre: "Note privée", contenu: "motdepasse123", source: "")
        let index: [String] = try depot.base.lignes("SELECT contenu FROM kb_fts") {
            String(cString: sqlite3_column_text($0, 0))
        }
        XCTAssertTrue(index.isEmpty, "aucun index FTS en clair pour l'espace privé")
        let res = try depot.rechercherDocuments(terme: "motdepasse123", espace: .prive)
        XCTAssertEqual(res.count, 1, "la recherche privée déchiffre en mémoire puis filtre")
    }

    func testCoffreChiffreAuRepos() throws {
        _ = try depot.ajouterEntreeCoffre(service: "mail", identifiant: "a@b.c", motDePasse: "s3cret!", note: "")
        let brut: [String] = try depot.base.lignes("SELECT donnees FROM coffre") {
            String(cString: sqlite3_column_text($0, 0))
        }
        XCTAssertFalse(brut[0].contains("s3cret!"))
        XCTAssertEqual(try depot.listerCoffre().first?.motDePasse, "s3cret!")
    }

    func testExportImportChiffre() throws {
        _ = try depot.ajouterTache(espace: .pro, titre: "Rapport", detail: "", priorite: .haute, echeance: nil)
        _ = try depot.ajouterTache(espace: .prive, titre: "SecretAlpha", detail: "x", priorite: .basse, echeance: nil)
        _ = try depot.ajouterNote(espace: .prive, titre: "Note privée", contenu: "contenu secret")
        _ = try depot.ajouterEntreeCoffre(service: "mail", identifiant: "a@b.c", motDePasse: "s3cret!", note: "")
        _ = try depot.ajouterDocumentKB(espace: .pro, titre: "Doc", contenu: "texte pro", source: "")

        let data = try depot.exporter()
        XCTAssertFalse(String(data: data, encoding: .utf8)?.contains("SecretAlpha") ?? true,
                       "l'export .hlbak ne doit contenir aucun clair")

        let depot2 = Depot(base: try BaseDeDonnees(memoire: true))
        try depot2.importer(data)
        XCTAssertEqual(try depot2.listerTaches(espace: .pro).count, 1)
        XCTAssertEqual(try depot2.listerTaches(espace: .prive).first?.titre, "SecretAlpha")
        XCTAssertEqual(try depot2.listerNotes(espace: .prive).first?.contenu, "contenu secret")
        XCTAssertEqual(try depot2.listerCoffre().first?.motDePasse, "s3cret!")
        XCTAssertEqual(try depot2.rechercherDocuments(terme: "texte", espace: .pro).count, 1,
                       "l'index FTS pro est reconstruit à l'import")
    }
}
