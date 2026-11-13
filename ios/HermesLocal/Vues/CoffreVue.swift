import SwiftUI

struct CoffreVue: View {
    @EnvironmentObject var modele: ModeleApp
    @State private var entrees: [EntreeCoffre] = []
    @State private var entreeSelectionnee: EntreeCoffre?
    @State private var afficheFormulaire = false
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            List {
                ForEach(entrees) { entree in
                    Button { entreeSelectionnee = entree } label: {
                        HStack {
                            Image(systemName: "key.fill").foregroundStyle(.secondary)
                            VStack(alignment: .leading) {
                                Text(entree.service).font(.headline)
                                Text(entree.identifiant).font(.caption).foregroundStyle(.secondary)
                            }
                        }
                    }
                    .swipeActions {
                        Button("Supprimer", role: .destructive) { supprimer(entree) }
                    }
                }
            }
            .navigationTitle("Coffre chiffré")
            .toolbar {
                ToolbarItem(placement: .primaryAction) {
                    Button { afficheFormulaire = true } label: { Image(systemName: "plus") }
                }
            }
            .sheet(isPresented: $afficheFormulaire) {
                FormulaireEntreeCoffre(modele: modele) { recharger() }
            }
            .sheet(item: $entreeSelectionnee) { entree in
                DetailEntreeCoffre(entree: entree, onSupprime: recharger)
            }
            .onAppear { recharger() }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func recharger() {
        do { entrees = try modele.depot.listerCoffre() }
        catch { erreur = error.localizedDescription }
    }

    private func supprimer(_ entree: EntreeCoffre) {
        do {
            try modele.depot.supprimerEntreeCoffre(id: entree.id)
            recharger()
        } catch { erreur = error.localizedDescription }
    }
}

struct FormulaireEntreeCoffre: View {
    @Environment(\.dismiss) private var dismiss
    let modele: ModeleApp
    let onEnregistre: () -> Void

    @State private var service = ""
    @State private var identifiant = ""
    @State private var motDePasse = ""
    @State private var note = ""
    @State private var erreur: String?

    var body: some View {
        NavigationStack {
            Form {
                TextField("Service", text: $service)
                TextField("Identifiant", text: $identifiant)
                SecureField("Mot de passe", text: $motDePasse)
                TextField("Note", text: $note, axis: .vertical)
            }
            .navigationTitle("Nouvelle entrée")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Annuler") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Enregistrer") { enregistrer() }
                        .disabled(service.trimmingCharacters(in: .whitespaces).isEmpty || motDePasse.isEmpty)
                }
            }
            .alert("Erreur", isPresented: .constant(erreur != nil)) {
                Button("OK") { erreur = nil }
            } message: { Text(erreur ?? "") }
        }
    }

    private func enregistrer() {
        do {
            _ = try modele.depot.ajouterEntreeCoffre(service: service.trimmingCharacters(in: .whitespaces),
                                                     identifiant: identifiant,
                                                     motDePasse: motDePasse, note: note)
            onEnregistre()
            dismiss()
        } catch { erreur = error.localizedDescription }
    }
}

struct DetailEntreeCoffre: View {
    @Environment(\.dismiss) private var dismiss
    let entree: EntreeCoffre
    let onSupprime: () -> Void

    @State private var motDePasseVisible = false

    var body: some View {
        NavigationStack {
            Form {
                Section("Service") {
                    Text(entree.service)
                    Text(entree.identifiant).foregroundStyle(.secondary)
                }
                Section("Mot de passe") {
                    HStack {
                        if motDePasseVisible {
                            Text(entree.motDePasse)
                        } else {
                            Text("••••••••")
                        }
                        Spacer()
                        Button(motDePasseVisible ? "Masquer" : "Afficher") {
                            motDePasseVisible.toggle()
                        }
                        Button { UIPasteboard.general.string = entree.motDePasse } label: {
                            Image(systemName: "doc.on.doc")
                        }
                    }
                }
                if !entree.note.isEmpty {
                    Section("Note") { Text(entree.note) }
                }
            }
            .navigationTitle("Entrée du coffre")
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Fermer") { dismiss() }
                }
                ToolbarItem(placement: .destructiveAction) {
                    Button("Supprimer", role: .destructive) {
                        dismiss()
                        onSupprime()
                    }
                }
            }
        }
    }
}
