import SwiftUI

struct TachesVue: View {
    @EnvironmentObject var modele: ModeleApp
    @State private var taches: [LigneTache] = []
    @State private var afficheFormulaire = false
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                SelecteurEspace()
                List {
                    ForEach(taches) { tache in
                        HStack(alignment: .top, spacing: 10) {
                            Image(systemName: tache.statut.icone)
                                .foregroundStyle(tache.statut == .faite ? .green : .secondary)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(tache.titre)
                                    .strikethrough(tache.statut == .faite)
                                if !tache.detail.isEmpty {
                                    Text(tache.detail).font(.caption).foregroundStyle(.secondary)
                                }
                                HStack(spacing: 8) {
                                    Text(tache.priorite.libelle).font(.caption2)
                                    if let echeance = tache.echeance, !echeance.isEmpty {
                                        Text("Échéance : \(echeance)").font(.caption2)
                                    }
                                }
                                .foregroundStyle(.secondary)
                            }
                        }
                        .swipeActions {
                            Button(tache.statut == .faite ? "À faire" : "Faite") {
                                changerStatut(tache, tache.statut == .faite ? .aFaire : .faite)
                            }
                            .tint(.green)
                            Button("Supprimer", role: .destructive) { supprimer(tache) }
                        }
                    }
                }
            }
            .navigationTitle("Tâches")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button { afficheFormulaire = true } label: { Image(systemName: "plus") }
                }
            }
            .sheet(isPresented: $afficheFormulaire) {
                FormulaireTache(modele: modele) { recharger() }
            }
            .onAppear { recharger() }
            .onChange(of: modele.espaceCourant) { _ in recharger() }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func recharger() {
        do { taches = try modele.depot.listerTaches(espace: modele.espaceCourant) }
        catch { erreur = error.localizedDescription }
    }

    private func changerStatut(_ tache: LigneTache, _ statut: StatutTache) {
        do {
            try modele.depot.definirStatutTache(id: tache.id, statut: statut)
            recharger()
        } catch { erreur = error.localizedDescription }
    }

    private func supprimer(_ tache: LigneTache) {
        do {
            try modele.depot.supprimerTache(id: tache.id)
            recharger()
        } catch { erreur = error.localizedDescription }
    }
}

struct FormulaireTache: View {
    @Environment(\.dismiss) private var dismiss
    let modele: ModeleApp
    let onEnregistre: () -> Void

    @State private var titre = ""
    @State private var detail = ""
    @State private var priorite: PrioriteTache = .moyenne
    @State private var avecEcheance = false
    @State private var echeance = Date()
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            Form {
                Section("Tâche") {
                    TextField("Titre", text: $titre)
                    TextField("Détail", text: $detail, axis: .vertical)
                }
                Section("Priorité") {
                    Picker("Priorité", selection: $priorite) {
                        ForEach(PrioriteTache.allCases, id: \.self) { Text($0.libelle).tag($0) }
                    }
                }
                Section("Échéance") {
                    Toggle("Définir une échéance", isOn: $avecEcheance)
                    if avecEcheance {
                        DatePicker("Date", selected: $echeance, displayedComponents: [.date, .hourMinute])
                    }
                }
            }
            .navigationTitle("Nouvelle tâche")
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
        let echeance = avecEcheance ? ISO8601DateFormatter().string(from: echeance) : nil
        do {
            _ = try modele.depot.ajouterTache(espace: modele.espaceCourant,
                                               titre: titre.trimmingCharacters(in: .whitespaces),
                                               detail: detail, priorite: priorite, echeance: echeance)
            onEnregistre()
            dismiss()
        } catch { erreur = error.localizedDescription }
    }
}
