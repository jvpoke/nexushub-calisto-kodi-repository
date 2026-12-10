# NexusHub Calisto — Repositório Kodi

Repositório Kodi para distribuição e atualização automática do addon `plugin.program.nexushub.calisto`.

## Como publicar no GitHub Pages

1. Crie um repositório público no GitHub.
2. Copie todos os arquivos desta pasta para a raiz do repositório.
3. No arquivo `addons/repository.nexushub.calisto/addon.xml`, troque:
   - `jvpoke` pelo seu usuário ou organização do GitHub;
   - `nexushub-calisto-kodi-repository` pelo nome exato do repositório.
4. Execute `python3 tools/build_repo.py`.
5. Faça commit e push para a branch `main`.
6. Em **Settings → Pages**, selecione **Deploy from a branch**, branch `main`, pasta `/ (root)`, e clique em **Save**.
7. No Kodi, instale o arquivo `addons/repository.nexushub.calisto/repository.nexushub.calisto-1.0.0.zip`.

A branch `main` é publicada como site estático. Depois de instalado, o Kodi consulta `addons.xml` e verifica `addons.xml.md5`; quando uma versão maior do addon é publicada, ela aparece como atualização normal do Kodi.

## Como lançar uma nova versão

Atualize o `addon.xml` do addon, gere o ZIP versionado e reconstrua os índices:

```bash
python3 tools/build_repo.py /caminho/para/plugin.program.nexushub.calisto-3.7.1.zip
```

O script valida o ID e a versão, copia o ZIP para `addons/plugin.program.nexushub.calisto/`, gera `addons.xml` e `addons.xml.md5`, e recria o pacote do repositório.

Importante: a versão no `addon.xml` precisa ser maior que a versão já instalada. O Kodi não atualiza para uma versão igual ou menor.

## Teste local

Para testar sem GitHub Pages:

```bash
python3 -m http.server 8080
```

Use a URL pública correspondente no `addon.xml` do repositório. O Kodi precisa acessar os arquivos por HTTP/HTTPS; abrir o ZIP localmente não fornece atualização automática.
