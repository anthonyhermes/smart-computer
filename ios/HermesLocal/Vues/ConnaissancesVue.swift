import SwiftUI

struct ConnaissancesVue: View {
    @EnvironmentObject var modele: ModeleApp
    @State private var terme = ""
    @State private var resultats: [LigneDocumentKB] = []
    @State private var documentSelectionne: LigneDocumentKB?
    @State private var afficheFormulaire = false
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                SelecteurEspace()
                List {
                    ForEach(resultats) { doc in
                        Button { documentSelectionne = doc } label: {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(doc.titre.isEmpty ? "Sans titre" : doc.titre).font(.headline)
                                Text(doc.contenu).lineLimit(2).font(.caption).foregroundStyle(.secondary)
                                if !doc.source.isEmpty {
                                    Text(doc.source).font(.caption2).foregroundStyle(.secondary)
                                }
                            }
                        }
                        .swipeActions {
                            Button("Supprimer", role: .destructive) { supprimer(doc) }
                        }
                    }
                }
                .searchable(text: $terme, prompt: "Rechercher dans la base locale")
            }
            .navigationTitle("Connaissances")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button { afficheFormulaire = true } label: { Image(systemName: "plus") }
                }
            }
            .sheet(isPresented: $afficheFormulaire) {
                FormulaireDocument(modele: modele) { rechercher() }
            }
            .sheet(item: $documentSelectionne) { doc in
                LectureDocument(document: doc)
            }
            .onAppear { rechercher() }
            .onChange(of: modele.espaceCourant) { _ in rechercher() }
            .onChange(of: terme) { _ in rechercher() }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func rechercher() {
        do {
            resultats = try modele.depot.rechercherDocuments(terme: terme, espace: modele.espaceCourant)
        } catch { erreur = error.localizedDescription }
    }

    private func supprimer(_ doc: LigneDocumentKB) {
        do {
            try modele.depot.supprimerDocumentKB(id: doc.id)
            rechercher()
        } catch { erreur = error.localizedDescription }
    }
}

struct FormulaireDocument: View {
    @Environment(\.dismiss) private var dismiss
    let modele: ModeleApp
    let onEnregistre: () -> Void

    @State private var titre = ""
    @State private var source = ""
    @State private var contenu = ""
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            Form {
                TextField("Titre", text: $titre)
                TextField("Source (fichier, URL interne…)", text: $source)
                TextEditor(text: $contenu).frame(minHeight: 220)
            }
            .navigationTitle("Nouveau document")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Annuler") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Enregistrer") { enregistrer() }
                        .disabled(contenu.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func enregistrer() {
        do {
            _ = try modele.depot.ajouterDocumentKB(espace: modele.espaceCourant,
                                                    titre: titre.trimmingCharacters(in: .whitespaces),
                                                    contenu: contenu, source: source)
            onEnregistre()
            dismiss()
        } catch { erreur = error.localizedDescription }
    }
}

struct LectureDocument: View {
    @Environment(\.dismiss) private var dismiss
    let document: LigneDocumentKB

    var body: some View {
        NavigationStack {
            ScrollView {
                Text(document.contenu)
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            .navigationTitle(document.titre.isEmpty ? "Document" : document.titre)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Fermer") { dismiss() }
                }
            }
        }
    }
}
