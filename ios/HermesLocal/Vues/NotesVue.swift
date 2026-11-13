import SwiftUI

struct NotesVue: View {
    @EnvironmentObject var modele: ModeleApp
    @State private var notes: [LigneNote] = []
    @State private var noteSelectionnee: LigneNote?
    @State private var afficheFormulaire = false
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                SelecteurEspace()
                List {
                    ForEach(notes) { note in
                        Button { noteSelectionnee = note } label: {
                            VStack(alignment: .leading, spacing: 2) {
                                Text(note.titre.isEmpty ? "Sans titre" : note.titre).font(.headline)
                                Text(note.contenu).lineLimit(2).font(.caption).foregroundStyle(.secondary)
                            }
                        }
                        .swipeActions {
                            Button("Supprimer", role: .destructive) { supprimer(note) }
                        }
                    }
                }
            }
            .navigationTitle("Notes")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button { afficheFormulaire = true } label: { Image(systemName: "plus") }
                }
            }
            .sheet(isPresented: $afficheFormulaire) {
                FormulaireNote(modele: modele, note: nil) { recharger() }
            }
            .sheet(item: $noteSelectionnee) { note in
                FormulaireNote(modele: modele, note: note) { recharger() }
            }
            .onAppear { recharger() }
            .onChange(of: modele.espaceCourant) { _ in recharger() }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func recharger() {
        do { notes = try modele.depot.listerNotes(espace: modele.espaceCourant) }
        catch { erreur = error.localizedDescription }
    }

    private func supprimer(_ note: LigneNote) {
        do {
            try modele.depot.supprimerNote(id: note.id)
            recharger()
        } catch { erreur = error.localizedDescription }
    }
}

struct FormulaireNote: View {
    @Environment(\.dismiss) private var dismiss
    let modele: ModeleApp
    let note: LigneNote?
    let onEnregistre: () -> Void

    @State private var titre: String
    @State private var contenu: String
    @State private var erreur: String?

    init(modele: ModeleApp, note: LigneNote?, onEnregistre: @escaping () -> Void) {
        self.modele = modele
        self.note = note
        self.onEnregistre = onEnregistre
        _titre = State(initialValue: note?.titre ?? "")
        _contenu = State(initialValue: note?.contenu ?? "")
    }

    var body: some View {
        NavigationStack {
            Form {
                TextField("Titre", text: $titre)
                TextEditor(text: $contenu)
                    .frame(minHeight: 240)
            }
            .navigationTitle(note == nil ? "Nouvelle note" : "Modifier la note")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Fermer") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Enregistrer") { enregistrer() }
                }
            }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func enregistrer() {
        do {
            if let note {
                try modele.depot.modifierNote(id: note.id, espace: modele.espaceCourant,
                                              titre: titre, contenu: contenu)
            } else {
                _ = try modele.depot.ajouterNote(espace: modele.espaceCourant, titre: titre, contenu: contenu)
            }
            onEnregistre()
            dismiss()
        } catch { erreur = error.localizedDescription }
    }
}
