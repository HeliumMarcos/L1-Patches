# L1 Patches (Português BR)

Bundle personalizado para **Morphe Manager / Morphe Desktop**, focado no **Prime Video Android TV**.

## Compatibilidade

Pacote `com.amazon.amazonvideo.livingroom` (Prime Video para Android TV).

| Versão do Prime Video | Bundle `v1.62.0` |
| --- | --- |
| [`6.24.13+v16.0.1.93-allAbis`](https://www.apkmirror.com/apk/amazon-mobile-llc/prime-video-android-tv-android-tv/prime-video-android-tv-6-24-13v16-0-1-93-allabis-release/) | Sete patches |
| [`6.24.15+v16.0.1.422-allAbis`](https://www.apkmirror.com/apk/amazon-mobile-llc/prime-video-android-tv-android-tv/prime-video-android-tv-6-24-15v16-0-1-422-allabis-release/) | Oito patches, experimental |

O Morphe determina a indicação **Recomendado** com base na compatibilidade do bundle carregado. O arquivo `L1-Patches-v1.62.0.mpp` também está disponível para importação local. [L1 Patches v1.62](https://github.com/HeliumMarcos/L1-Patches/releases/tag/v1.62.0)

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

O cache, os APKs salvos e o comportamento de atualização pertencem ao Morphe Manager. Este repositório não pode apagá-los nem obrigar o gerenciador a invalidar versões antigas. A fonte **TV Morphe Patches** pode ter patches sobrepostos; evite combinar patches conflitantes.

## Bundle atual (`v1.62.0`)

- **Mid-roll:** o localizador de [ajstrick81 v1.64.0](https://github.com/ajstrick81/morphe-androidtv-patches/releases/tag/v1.64.0) identifica o parser em tempo de execução nas duas ABIs. O L1 exige um resultado único e confere se a escrita cabe em um segmento executável mapeado.
- **Force highest quality:** opcional nas duas versões. O patch altera as capacidades de decodificação reportadas e pode causar falhas de reprodução. A disponibilidade das resoluções continua sujeita à seleção de stream pelo app.
- **Prime Video live commercial-break slate:** opcional e experimental, disponível na `6.24.15`. Quando detecta o intervalo de um esporte ao vivo, cobre os comerciais e silencia o player até o jogo voltar. Use o direcional do controle enquanto a tela estiver visível para escolher entre o painel animado, placares ao vivo da ESPN ou a tela preta. [Guia do upstream](https://github.com/ajstrick81/morphe-androidtv-patches/blob/v1.65.0/docs/slates/PRIMEVIDEO_LIVE_SLATE.md)
- **Escopo:** o bundle contém os patches do Prime Video. A extensão de esportes é incorporada ao APK quando o patch correspondente é selecionado.

A aplicação dos patches foi testada no Morphe Desktop com os dois APKMs originais. O teste do localizador nativo passou com as bibliotecas ARM32 e ARM64 de ambas as versões. A reprodução e o comportamento da tela de intervalos deste bundle ainda precisam ser testados em uma TV.

### Compilar

O build usa os fontes GPLv3 de [ajstrick81 v1.65.0](https://github.com/ajstrick81/morphe-androidtv-patches/tree/8e4fb723f15cad6f7ae79f13b3be66f4289051bb), com as alterações locais em `src/`. Use Python 3, Git, JDK com `java` e `javac` no PATH, SDK Android 34, NDK `27.2.12479018`, CMake `3.22.1` do SDK, o diretório `lib` do Gradle `9.5.0` (Kotlin `2.3.20`) e o [JAR Morphe Desktop `2.1.1`](https://github.com/MorpheApp/morphe-desktop/releases/tag/v2.1.1) (Patcher `2.3.0`). O script baixa as dependências de compilação do Google Maven e do Maven Central.

```powershell
git clone --depth 1 --branch v1.65.0 https://github.com/ajstrick81/morphe-androidtv-patches.git upstream-androidtv
python build.py --upstream upstream-androidtv --morphe caminho/morphe-desktop-2.1.1-all.jar --kotlin-lib caminho/gradle-9.5.0/lib --sdk caminho/Android/Sdk --output release
```

O script compila as duas bibliotecas nativas e as extensões, gera o `.mpp` e extrai dele a lista de patches. Em uma publicação, use a lista gerada e atualize `patches-bundle.json` depois de verificar o download da nova release.

## Créditos e licença

Baseado em [ajstrick81/morphe-androidtv-patches](https://github.com/ajstrick81/morphe-androidtv-patches) e [semicoloncolonel/tv-morphe-patches](https://github.com/semicoloncolonel/tv-morphe-patches).

Licença **GPLv3**.
