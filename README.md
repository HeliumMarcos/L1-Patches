# L1 Patches (Português BR)

Bundle personalizado para **Morphe Manager / Morphe Desktop**, focado no **Prime Video Android TV**.

## Compatibilidade

Pacote `com.amazon.amazonvideo.livingroom` (Prime Video para Android TV).

| Versão do Prime Video | Bundle `v1.63.0` |
| --- | --- |
| [`6.24.13+v16.0.1.93-allAbis`](https://www.apkmirror.com/apk/amazon-mobile-llc/prime-video-android-tv-android-tv/prime-video-android-tv-6-24-13v16-0-1-93-allabis-release/) | Oito patches |
| [`6.24.15+v16.0.1.422-allAbis`](https://www.apkmirror.com/apk/amazon-mobile-llc/prime-video-android-tv-android-tv/prime-video-android-tv-6-24-15v16-0-1-422-allabis-release/) | Nove patches, experimental |

O Morphe determina a indicação **Recomendado** com base na compatibilidade do bundle carregado. O arquivo `L1-Patches-v1.63.0.mpp` também está disponível para importação local. [L1 Patches v1.63](https://github.com/HeliumMarcos/L1-Patches/releases/tag/v1.63.0)

## Adicionar e atualizar no Morphe Manager

**Recomendado: adicionar pelo endereço do repositório**, para permitir que o Morphe acompanhe as atualizações da fonte:

```text
https://github.com/HeliumMarcos/L1-Patches
```

Também é possível usar diretamente os metadados:

```text
https://raw.githubusercontent.com/HeliumMarcos/L1-Patches/main/patches-bundle.json
```

1. Abra **Fontes de patches** → **Adicionar fonte** e informe o endereço.
2. Em atualizações futuras, use **Atualizar** no cartão da fonte.
3. Se ainda aparecerem versões removidas, confirme que a fonte baixou o bundle atualizado. Se necessário, remova e adicione novamente a fonte para reconstruir os dados locais.

Ao preparar o APK em um celular para instalar na TV, deixe **Optimize for device architecture** desligado no modo avançado. Assim o APK mantém ARM32 e ARM64 mesmo que o celular e a TV usem arquiteturas diferentes. Confira se a fonte indica `1.63.0` e se **Auto-skip** aparece na lista.

A versão 6.24.13 continua como alvo padrão do L1 por compatibilidade com a v1.62.0. O projeto ajstrick81 a classifica como experimental. A indicação no Manager não garante reprodução em todos os aparelhos.

## Regra obrigatória de versionamento

**Toda modificação publicada deve gerar uma nova versão, sem reutilizar a versão anterior.** Isso inclui alterações em patches, compatibilidade, código-fonte, metadados e documentação. Para mudanças que afetam o bundle, o lançamento só está concluído quando todos os itens abaixo estiverem sincronizados:

1. Incrementar a versão (por exemplo, `v1.61.1` → `v1.61.2`); nunca sobrescrever uma release anterior.
2. Recompilar e verificar o arquivo `.mpp` quando houver alterações que afetem o bundle.
3. Publicar uma nova GitHub Release com o artefato correspondente.
4. Atualizar juntos `version`, `download_url` e a descrição de `patches-bundle.json`.
5. Atualizar o README e conferir que a versão anunciada coincide com a release e o arquivo baixado.
6. Testar a atualização no Morphe Manager, inclusive se versões removidas deixam de ser oferecidas.

Para mudanças exclusivamente documentais, incrementar a versão documental ou registrar um novo release de manutenção conforme o processo adotado, sem alegar que um bundle foi recompilado quando não foi. **Nunca apontar os metadados para um arquivo de release inexistente.** Um commit isolado não publica automaticamente uma nova release; essa sequência precisa ser executada em cada atualização.

**Importante:** a lista de versões é derivada do bundle `.mpp` efetivamente carregado. Alterar apenas `patches-list.json`, `README.md` ou a descrição do JSON não substitui o conteúdo de um bundle já instalado. Ao alterar a compatibilidade dos patches, é necessário **recompilar o `.mpp` e publicar uma nova release**, atualizando `version` e `download_url` em `patches-bundle.json`. Não reutilize o mesmo número de versão para bundles diferentes.

O cache, os APKs salvos e o comportamento de atualização pertencem ao Morphe Manager. Este repositório não pode apagá-los nem obrigar o gerenciador a invalidar versões antigas. A fonte **TV Stream Patches** pode ter patches sobrepostos; evite combinar patches conflitantes.

## Bundle atual (`v1.63.0`)

- **Mid-roll:** o localizador de [ajstrick81 v1.64.0](https://github.com/ajstrick81/morphe-androidtv-patches/releases/tag/v1.64.0) identifica o parser em tempo de execução nas duas ABIs. O L1 exige um resultado único e confere se a escrita cabe em um segmento executável mapeado.
- **Force highest quality:** opcional nas duas versões. O patch altera as capacidades de decodificação reportadas e pode causar falhas de reprodução. A disponibilidade das resoluções continua sujeita à seleção de stream pelo app.
- **Auto-skip** fica desligado por padrão nas duas versões. Ao ativá-lo, escolha **Skip intros** para pular aberturas e **Skip recaps** para pular recapitulações. Ambas vêm marcadas. O recurso experimental depende dos tempos enviados pelo Prime Video e da permissão para avançar na sessão de mídia. Funciona de forma independente da seleção de Skip ads.
- **Prime Video live commercial-break slate** é opcional e experimental na 6.24.15. Durante um intervalo, pressione o direcional, escolha com cima/baixo e confirme com OK. A opção inicial é **Classic slate**. **Prime Video slate** abre o estádio animado local, com retorno ao clássico se o WebView estiver indisponível. **Live scores** consulta a ESPN e **Blank** exibe uma tela preta.
- **Retorno do jogo** usa também o tamanho dos quadros para reconhecer comerciais convertidos a 60 fps. O detector pode antecipar ou atrasar o retorno da imagem e do áudio. Depois de confirmar a volta à taxa cheia, a espera adicional é limitada a cerca de 35 segundos. Sem dados de tamanho, usa a cadência dos quadros. [Histórico dos testes do detector](https://github.com/ajstrick81/morphe-androidtv-patches/issues/381)
- **Escopo** limitado ao Prime Video Android TV. O APK recebe a extensão de esportes e a página Stadium somente quando o patch de intervalos é selecionado.

### Verificações da v1.63.0

O Morphe Desktop 2.1.1 aplicou quatro configurações em cada APKM original. Foram testados os padrões, todos os patches compatíveis e Auto-skip isolado com cada opção separadamente. Também foram aplicados todos os patches compatíveis nos dois APKMs com o Morphe Desktop 2.7.0 e 2.9.0. Os testes inspecionam o DEX, as duas bibliotecas nativas e a presença da página Stadium. Os testes do localizador encontraram um único candidato em cada uma das quatro combinações de versão e ABI.

A reprodução em TV, o controle remoto, a sincronização do áudio e a atualização no Morphe Manager ainda precisam de validação em aparelho. Para voltar à versão anterior, importe o [bundle v1.62.0](https://github.com/HeliumMarcos/L1-Patches/releases/tag/v1.62.0) e reaplique os patches ao APKM original.

### Compilar

O build usa os fontes GPLv3 de [ajstrick81 v1.73.2](https://github.com/ajstrick81/morphe-androidtv-patches/tree/f96bb4433277dec06e4e796aa9831a0aadcf4a79), com as alterações locais em `src/`. Use Python 3, Git, JDK com `java` e `javac` no PATH, SDK Android 34, NDK `27.2.12479018`, CMake `3.22.1` do SDK, o diretório `lib` do Gradle `9.5.0` (Kotlin `2.3.20`) e o [JAR Morphe Desktop `2.1.1`](https://github.com/MorpheApp/morphe-desktop/releases/tag/v2.1.1) (Patcher `2.3.0`). O build verifica por SHA-256 o JAR do Morphe e os downloads do Google Maven e Maven Central. Também executa os testes de segmentos de episódios e do detector de fim de intervalo.

```powershell
git clone --depth 1 --branch v1.73.2 https://github.com/ajstrick81/morphe-androidtv-patches.git upstream-androidtv
python build.py --upstream upstream-androidtv --morphe caminho/morphe-desktop-2.1.1-all.jar --kotlin-lib caminho/gradle-9.5.0/lib --sdk caminho/Android/Sdk --output release
```

O script compila as duas bibliotecas nativas e as extensões, gera o `.mpp` e extrai dele a lista de patches. Em uma publicação, use a lista gerada e atualize `patches-bundle.json` depois de verificar o download da nova release.

Para repetir as oito verificações locais depois de compilar, forneça os dois APKMs originais na ordem indicada. O teste usa arquivos temporários e não instala os aplicativos.

```powershell
python tests/integration.py caminho/morphe-desktop-2.1.1-all.jar release/L1-Patches-v1.63.0.mpp caminho/6.24.13.apkm caminho/6.24.15.apkm
```

## Créditos e licença

Baseado em [ajstrick81/morphe-androidtv-patches](https://github.com/ajstrick81/morphe-androidtv-patches) e [semicoloncolonel/tv-stream-patches](https://github.com/semicoloncolonel/tv-stream-patches).

O Auto-skip foi adaptado de [semicoloncolonel 8207989](https://github.com/semicoloncolonel/tv-stream-patches/tree/820798903ea7c3d19fb3995dadea6061de351ea6). A tela e o teste do retorno da transmissão foram adaptados de [ajstrick81 c066595](https://github.com/ajstrick81/morphe-androidtv-patches/commit/c066595afeedd78ae3020f776a52e781b91a8023), sem coletar os diagnósticos adicionais daquela build.

Licença **GPLv3**.
