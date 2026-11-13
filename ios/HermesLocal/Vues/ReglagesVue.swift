import SwiftUI
import UIKit
import UniformTypeServices

struct ReglagesVue: View {
    @EnvironmentObject var modele: ModeleApp
    @State private var stats: [(String, Int)] = []
    @State private var urlExport: URL?
    @State private var affichePartage = false
    @State private var afficheSelecteur = false
    @State private var confirmationEffacement = false
    @State private var message: String?
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            Form {
                Section("Vie privée") {
                    Text("100 % local : aucune donnée ne quitte l'iPhone, aucun compte, aucun réseau. "
                         + "Chiffrement AES-256-GCM (CryptoKit), clé dans le Keychain. "
                         + "L'espace privé est chiffré au repos ; l'index de recherche ne concerne que l'espace pro.")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Section("Contenu local") {
                    ForEach(stats, id: \.0) { nom, compte in
                        HStack {
                            Text(nom)
                            Spacer()
                            Text("\(compte)").foregroundStyle(.secondary)
                        }
                    }
                }
                Section("Sauvegarde") {
                    Button {
                        exporter()
                    } label: {
                        Label("Exporter (.hlbak chiffré)", systemImage: "square.and.arrow.up")
                    }
                    Button {
                        afficheSelecteur = true
                    } label: {
                        Label("Importer un .hlbak", systemImage: "square.and.arrow.down")
                    }
                    Text("L'export est un fichier chiffré AES-256-GCM : transmissible par AirDrop, mail ou iCloud, "
                         + "il reste illisible sans la clé de cet appareil. L'import remplace tout le contenu local.")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Section {
                    Button("Effacer toutes les données", role: .destructive) {
                        confirmationEffacement = true
                    }
                }
            }
            .navigationTitle("Réglages")
            .sheet(isPresented: $affichePartage) {
                if let urlExport { FeuillePartage(activityItems: [urlExport]) }
            }
            .sheet(isPresented: $afficheSelecteur) {
                SelecteurDocument(types: [.data]) { url in importer(url) }
            }
            .confirmationDialog("Effacer toutes les données locales ?", isPresented: $confirmationEffacement,
                                titleVisibility: .visible) {
                Button("Tout effacer", role: .destructive) { effacer() }
                Button("Annuler", role: .cancel) {}
            }
            .alert("Information", isPresented: .constant(message != nil)) {
                Button("OK") { message = nil }
            } message: { Text(message ?? "") }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
            .onAppear { rechargerStats() }
        }
    }

    private func rechargerStats() {
        do {
            stats = [
                ("Tâches pro", try modele.depot.compteur("taches", espace: .pro)),
                ("Tâches privées", try modele.depot.compteur("taches", espace: .prive)),
                ("Notes pro", try modele.depot.compteur("notes", espace: .pro)),
                ("Notes privées", try modele.depot.compteur("notes", espace: .prive)),
                ("Événements", try modele.depot.compteur("agenda")),
                ("Documents KB", try modele.depot.compteur("kb_documents")),
                ("Entrées du coffre", try modele.depot.compteur("coffre"))
            ]
        } catch { erreur = error.localizedDescription }
    }

    private func exporter() {
        do {
            let data = try modele.depot.exporter()
            let url = FileManager.default.temporaryDirectory
                .appendingPathComponent("export-hermes-\(Int(Date().timeIntervalSince1970)).hlbak")
            try data.write(to: url, options: .atomic)
            urlExport = url
            affichePartage = true
        } catch { erreur = error.localizedDescription }
    }

    private func importer(_ url: URL) {
        do {
            let acces = url.startAccessingSecurityScopedResource()
            defer { if acces { url.stopAccessingSecurityScopedResource() } }
            let data = try Data(contentsOf: url)
            try modele.depot.importer(data)
            message = "Import réussi : le contenu local a été remplacé."
            rechargerStats()
        } catch { erreur = error.localizedDescription }
    }

    private func effacer() {
        do {
            try modele.depot.effacerTout()
            message = "Toutes les données locales ont été effacées."
            rechargerStats()
        } catch { erreur = error.localizedDescription }
    }
}

struct FeuillePartage: UIViewControllerRepresentable {
    let activityItems: [Any]

    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: activityItems, applicationActivities: nil)
    }

    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}

struct SelecteurDocument: UIViewControllerRepresentable {
    let types: [UTType]
    let onPick: (URL) -> Void

    func makeUIViewController(context: Context) -> UIDocumentPickerViewController {
        let picker = UIDocumentPickerViewController(forOpeningContentTypes: types)
        picker.delegate = context.coordinator
        return picker
    }

    func updateUIViewController(_ uiViewController: UIDocumentPickerViewController, context: Context) {}

    func makeCoordinator() -> Coordinateur {
        Coordinateur(onPick: onPick)
    }

    final class Coordinateur: NSObject, UIDocumentPickerDelegate {
        let onPick: (URL) -> Void

        init(onPick: @escaping (URL) -> Void) {
            self.onPick = onPick
        }

        func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
            guard let url = urls.first else { return }
            onPick(url)
        }
    }
}
