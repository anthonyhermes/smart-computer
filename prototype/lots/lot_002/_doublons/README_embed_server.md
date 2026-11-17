# Serveur d'embedding persistant

Problème résolu : chaque invocation CLI de `ask_kb.py` / `answer_local.py` rechargeait
`SentenceTransformer` (~30 s). Mesure avant/après : **30,1 s → 1,6 s par appel**.

## Démarrage

```bash
C:/Users/antho/iCloudDrive/ia/.venv/Scripts/python.exe \
  C:/Users/antho/iCloudDrive/ia/cas_usages/knowledge_base/code/embed_server.py --warmup
```

Écoute sur `http://127.0.0.1:8082`.

- `GET /health` → `{"status":"ok","model":"...","dim":384}`
- `POST /embed` `{"texts":["..."]}` → `{"embeddings":[[...]]}`

## Comportement côté client

`ask_kb.get_embedding_function()` teste `/health` (timeout 1,5 s) :
- serveur présent → `RemoteEmbeddingFunction` (HTTP)
- serveur absent → repli automatique sur le modèle local (comportement historique, ~30 s)

Aucun échec dur : le pipeline fonctionne sans le serveur, juste plus lentement.

## Point technique important

La collection `kb_technique` a `sentence_transformer` **persisté** dans sa configuration.
Passer une embedding function différente à `get_collection()` lève :

```
ValueError: Embedding function conflict: new: remote-... vs persisted: sentence_transformer
```

La solution retenue : ne pas injecter l'EF dans chromadb. On calcule le vecteur nous-mêmes
et on interroge avec `query_embeddings=` (et non `query_texts=`). La collection garde son EF
persistée, la recherche utilise celle qu'on veut.

## Démarrage automatique (optionnel)

Tâche planifiée Windows, à l'ouverture de session :

```bash
schtasks //Create //SC ONLOGON //TN "KB embed server" //TR "\"C:\Users\antho\iCloudDrive\ia\.venv\Scripts\pythonw.exe\" \"C:\Users\antho\iCloudDrive\ia\cas_usages\knowledge_base\code\embed_server.py\" --warmup"
```
