import SwiftUI

@main
struct HermesLocalApp: App {
    @StateObject private var modele = ModeleApp()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(modele)
        }
    }
}

struct ContentView: View {
    @EnvironmentObject var modele: ModeleApp

    var body: some View {
        TabView {
            TachesVue()
                .tabItem { Label("Tâches", systemImage: "checkmark.circle") }
            NotesVue()
                .tabItem { Label("Notes", systemImage: "note.text") }
            AgendaVue()
                .tabItem { Label("Agenda", systemImage: "calendar") }
            ConnaissancesVue()
                .tabItem { Label("Connaissances", systemImage: "brain") }
            CoffreVue()
                .tabItem { Label("Coffre", systemImage: "lock.shield") }
            ReglagesVue()
                .tabItem { Label("Réglages", systemImage: "gearshape") }
        }
        .alert("Erreur", isPresented: .constant(modele.erreur != nil)) {
            Button("OK") { modele.erreur = nil }
        } message: {
            Text(modele.erreur ?? "")
        }
    }
}

/// Sélecteur Pro / Privé partagé par toutes les vues.
struct SelecteurEspace: View {
    @EnvironmentObject var modele: ModeleApp

    var body: some View {
        Picker("Espace", selection: $modele.espaceCourant) {
            ForEach(Espace.allCases) { espace in
                Label(espace.libelle, systemImage: espace.icone).tag(espace)
            }
        }
        .pickerStyle(.segmented)
        .padding(.horizontal)
        .padding(.top, 4)
    }
}
