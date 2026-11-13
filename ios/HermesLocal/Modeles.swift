import Foundation

enum Espace: String, Codable, CaseIterable, Identifiable {
    case pro, prive

    var id: String { rawValue }
    var libelle: String { self == .pro ? "Pro" : "Privé" }
    var icone: String { self == .pro ? "briefcase.fill" : "lock.fill" }
}

enum StatutTache: String, Codable, CaseIterable {
    case aFaire = "a_faire"
    case enCours = "en_cours"
    case faite = "faite"
    case annulee = "annulee"

    var libelle: String {
        switch self {
        case .aFaire: return "À faire"
        case .enCours: return "En cours"
        case .faite: return "Faite"
        case .annulee: return "Annulée"
        }
    }

    var icone: String {
        switch self {
        case .aFaire: return "circle"
        case .enCours: return "circle.dotted"
        case .faite: return "checkmark.circle.fill"
        case .annulee: return "xmark.circle"
        }
    }
}

enum PrioriteTache: String, Codable, CaseIterable {
    case haute, moyenne, basse

    var libelle: String {
        switch self {
        case .haute: return "Haute"
        case .moyenne: return "Moyenne"
        case .basse: return "Basse"
        }
    }
}

// MARK: - Contenus stockés dans la colonne `donnees` (JSON clair en pro, chiffré en privé)

struct DonneesTache: Codable {
    var titre: String
    var detail: String
}

struct DonneesNote: Codable {
    var titre: String
    var contenu: String
}

struct DonneesEvenement: Codable {
    var titre: String
    var debut: String
    var fin: String?
    var lieu: String
    var note: String
}

struct DonneesDocumentKB: Codable {
    var titre: String
    var contenu: String
}

struct DonneesCoffre: Codable {
    var service: String
    var identifiant: String
    var motDePasse: String
    var note: String
}

// MARK: - Lignes renvoyées à l'UI (déchiffrées en mémoire)

struct LigneTache: Identifiable {
    var id: Int64
    var espace: Espace
    var statut: StatutTache
    var priorite: PrioriteTache
    var echeance: String?
    var creeLe: String
    var titre: String
    var detail: String
}

struct LigneNote: Identifiable {
    var id: Int64
    var espace: Espace
    var creeLe: String
    var modifieLe: String
    var titre: String
    var contenu: String
}

struct LigneEvenement: Identifiable {
    var id: Int64
    var espace: Espace
    var titre: String
    var debut: String
    var fin: String?
    var lieu: String
    var note: String
}

struct LigneDocumentKB: Identifiable {
    var id: Int64
    var espace: Espace
    var source: String
    var creeLe: String
    var titre: String
    var contenu: String
}

struct EntreeCoffre: Identifiable {
    var id: Int64
    var service: String
    var identifiant: String
    var motDePasse: String
    var note: String
}

// MARK: - Export chiffré (.hlbak)

/// Ligne brute telle que stockée (le champ `donnees` reste chiffré pour l'espace privé).
struct LigneBrute: Codable {
    var espace: String
    var statut: String?
    var priorite: String?
    var echeance: String?
    var creeLe: String?
    var modifieLe: String?
    var debut: String?
    var source: String?
    var donnees: String
}

struct ExportHermes: Codable {
    var version: Int
    var exporteLe: String
    var taches: [LigneBrute]
    var notes: [LigneBrute]
    var agenda: [LigneBrute]
    var kb: [LigneBrute]
    var coffre: [LigneBrute]
}
