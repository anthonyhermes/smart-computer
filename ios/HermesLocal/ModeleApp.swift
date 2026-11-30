import Foundation
import Combine

/// État partagé de l'app : espace courant + accès au depot local.
final class ModeleApp: ObservableObject {
    @Published var espaceCourant: Espace = .pro
    @Published var erreur: String?

    let depot: Depot

    init() {
        let dossier = FileManager.default
            .url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
            .appendingPathComponent("HermesLocal", isDirectory: true)
        do {
            try FileManager.default.createDirectory(at: dossier, withIntermediateDirectories: true)
            // Data Protection iOS : chiffrement at-rest de tout le dossier (classe complete)
            try? FileManager.default.setAttributes([.protectionKey: FileProtectionType.complete],
                                                   ofItemAtPath: dossier.path)
        }
        let url = dossier.appendingPathComponent("hermes.sqlite3")
        if let base = try? BaseDeDonnees(url: url) {
            self.depot = Depot(base: base)
        } else if let secours = try? BaseDeDonnees(memoire: true) {
            self.depot = Depot(base: secours)
            self.erreur = "Base locale illisible : session temporaire en mémoire (aucune donnée ne sera conservée)."
        } else {
            preconditionFailure("SQLite indisponible")
        }
    }
}
