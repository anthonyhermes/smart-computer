import Foundation
import CryptoKit
import Security

enum ErreurChiffrement: Error, LocalizedError {
    case porteClesIndisponible(Int32)
    case donneesInvalides
    case dechiffrementEchoue

    var errorDescription: String? {
        switch self {
        case .porteClesIndisponible(let statut):
            return "Keychain indisponible (OSStatus \(statut))"
        case .donneesInvalides:
            return "Données chiffrées invalides"
        case .dechiffrementEchoue:
            return "Déchiffrement impossible (données altérées ou mauvaise clé)"
        }
    }
}

/// Chiffrement local AES-256-GCM (CryptoKit).
///
/// La clé maîtresse (256 bits) est générée à la première utilisation et stockée
/// dans le Keychain avec `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` :
/// elle ne quitte jamais l'appareil et n'est pas sauvegardée dans iCloud.
/// Format scellé : `HL01` + (nonce + texte chiffré + tag) combinés (AES.GCM).
final class CoffreChiffrement {
    static let partage = CoffreChiffrement()

    private let service = "com.anthonyhermes.hermeslocal"
    private let compte = "cle-maitresse"
    private let enTete = Data("HL01".utf8)

    private init() {}

    // MARK: - Keychain

    private func lireCle() throws -> SymmetricKey {
        let requete: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: compte,
            kSecReturnData as String: true,
            kSecMatchLimit as String: kSecMatchLimitOne
        ]
        var resultat: CFTypeRef?
        let statut = SecItemCopyMatching(requete as CFDictionary, &resultat)
        if statut == errSecSuccess, let donnees = resultat as? Data, !donnees.isEmpty {
            return SymmetricKey(data: donnees)
        }
        if statut == errSecItemNotFound {
            let cle = SymmetricKey(size: .bits256)
            let donnees = cle.withUnsafeRawRepresentation { Data($0) }
            let ajout: [String: Any] = [
                kSecClass as String: kSecClassGenericPassword,
                kSecAttrService as String: service,
                kSecAttrAccount as String: compte,
                kSecValueData as String: donnees,
                kSecAttrAccessible as String: kSecAttrAccessibleWhenUnlockedThisDeviceOnly
            ]
            let statutAjout = SecItemAdd(ajout as CFDictionary, nil)
            guard statutAjout == errSecSuccess else {
                throw ErreurChiffrement.porteClesIndisponible(statutAjout)
            }
            return cle
        }
        throw ErreurChiffrement.porteClesIndisponible(statut)
    }

    // MARK: - AES-GCM

    func sceller(_ clair: Data) throws -> Data {
        let cle = try lireCle()
        let scelle = try AES.GCM.seal(clair, using: cle)
        guard let combine = scelle.combined else { throw ErreurChiffrement.donneesInvalides }
        return enTete + combine
    }

    func ouvrir(_ binaire: Data) throws -> Data {
        guard binaire.count > enTete.count + 28, binaire.prefix(enTete.count) == enTete else {
            throw ErreurChiffrement.donneesInvalides
        }
        let combine = Data(binaire.dropFirst(enTete.count))
        let scelle = try AES.GCM.SealedBox(combined: combine)
        let cle = try lireCle()
        do {
            return try AES.GCM.open(scelle, using: cle)
        } catch {
            throw ErreurChiffrement.dechiffrementEchoue
        }
    }

    func scellerTexte(_ texte: String) throws -> String {
        try sceller(Data(texte.utf8)).base64EncodedString()
    }

    func ouvrirTexte(_ base64: String) throws -> String {
        guard let binaire = Data(base64Encoded: base64) else { throw ErreurChiffrement.donneesInvalides }
        let clair = try ouvrir(binaire)
        guard let texte = String(data: clair, encoding: .utf8) else { throw ErreurChiffrement.donneesInvalides }
        return texte
    }
}
