import XCTest
@testable import HermesLocal

final class ChiffrementTests: XCTestCase {
    func testAllerRetourAESGCM() throws {
        let clair = Data("bonjour hermes".utf8)
        let scelle = try CoffreChiffrement.partage.sceller(clair)
        XCTAssertTrue(scelle.prefix(4) == Data("HL01".utf8))
        XCTAssertEqual(try CoffreChiffrement.partage.ouvrir(scelle), clair)
    }

    func testTexteBase64() throws {
        let scelle = try CoffreChiffrement.partage.scellerTexte("accentué €")
        XCTAssertEqual(try CoffreChiffrement.partage.ouvrirTexte(scelle), "accentué €")
    }

    func testDonneesAltereesRefusees() throws {
        var scelle = try CoffreChiffrement.partage.sceller(Data("intègre".utf8))
        scelle[scelle.count - 1] ^= 0xFF
        XCTAssertThrowsError(try CoffreChiffrement.partage.ouvrir(scelle))
    }

    func testMauvaisPrefixeRefuse() {
        XCTAssertThrowsError(try CoffreChiffrement.partage.ouvrir(Data("XXXX".utf8)))
        XCTAssertThrowsError(try CoffreChiffrement.partage.ouvrirTexte("pas du base64 valide !!!"))
    }
}
