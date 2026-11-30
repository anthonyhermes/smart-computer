import SwiftUI

struct AgendaVue: View {
    @EnvironmentObject var modele: ModeleApp
    @State private var evenements: [LigneEvenement] = []
    @State private var afficheFormulaire = false
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                SelecteurEspace()
                List {
                    ForEach(evenements) { evt in
                        VStack(alignment: .leading, spacing: 2) {
                            Text(evt.titre).font(.headline)
                            Text(evt.debut).font(.caption).foregroundStyle(.secondary)
                            if !evt.lieu.isEmpty {
                                Label(evt.lieu, systemImage: "mappin.and.ellipse")
                                    .font(.caption2).foregroundStyle(.secondary)
                            }
                            if !evt.note.isEmpty {
                                Text(evt.note).font(.caption).foregroundStyle(.secondary)
                            }
                        }
                        .swipeActions {
                            Button("Supprimer", role: .destructive) { supprimer(evt) }
                        }
                    }
                }
            }
            .navigationTitle("Agenda")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button { afficheFormulaire = true } label: { Image(systemName: "plus") }
                }
            }
            .sheet(isPresented: $afficheFormulaire) {
                FormulaireEvenement(modele: modele) { recharger() }
            }
            .onAppear { recharger() }
            .onChange(of: modele.espaceCourant) { _ in recharger() }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func recharger() {
        do { evenements = try modele.depot.listerEvenements(espace: modele.espaceCourant) }
        catch { erreur = error.localizedDescription }
    }

    private func supprimer(_ evt: LigneEvenement) {
        do {
            try modele.depot.supprimerEvenement(id: evt.id)
            recharger()
        } catch { erreur = error.localizedDescription }
    }
}

struct FormulaireEvenement: View {
    @Environment(\.dismiss) private var dismiss
    let modele: ModeleApp
    let onEnregistre: () -> Void

    @State private var titre = ""
    @State private var debut = Date()
    @State private var avecFin = false
    @State private var fin = Date().addingTimeInterval(3600)
    @State private var lieu = ""
    @State private var note = ""
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            Form {
                TextField("Titre", text: $titre)
                DatePicker("Début", selected: $debut)
                Toggle("Ajouter une fin", isOn: $avecFin)
                if avecFin {
                    DatePicker("Fin", selected: $fin)
                }
                TextField("Lieu", text: $lieu)
                TextField("Note", text: $note, axis: .vertical)
            }
            .navigationTitle("Nouvel événement")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Annuler") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Enregistrer") { enregistrer() }
                        .disabled(titre.trimmingCharacters(in: .whitespaces).isEmpty)
                }
            }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func enregistrer() {
        let formateur = ISO8601DateFormatter()
        do {
            _ = try modele.depot.ajouterEvenement(espace: modele.espaceCourant,
                                                  titre: titre.trimmingCharacters(in: .whitespaces),
                                                  debut: formateur.string(from: debut),
                                                  fin: avecFin ? formateur.string(from: fin) : nil,
                                                  lieu: lieu, note: note)
            onEnregistre()
            dismiss()
        } catch { erreur = error.localizedDescription }
    }
}
