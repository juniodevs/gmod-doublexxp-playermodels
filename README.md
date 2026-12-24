# DoubleXXP PM Pack (Garry's Mod)

Pacote de **Playermodels**, **Ragdolls** e **NPCs (Aliados e Hostis)** estilizados com **Cel-Shading**, **Contorno Preto** (bodygroup opcional `outline`) e **Jigglebones** para **Garry's Mod**.

## Personagens inclusos (Playermodel + NPC Aliado + NPC Hostil)

- **`juniodevolos`** (Jester) — jigglebones nas pontas do chapéu e saia
- **`Indy`** — meia-calça preta contínua, tênis rígidos e jigglebones na saia plissada (4 painéis), capuz e brincos de cruz
- **`Vickz`** — botas rígidas e jigglebones nas orelhas élficas, coque e pontas do cabelo traseiro
- **`Luis`** — moletom oversized, sapatos rígidos e jigglebone na ponta traseira do capuz
- **`Rady`** — tênis rígidos e jigglebones no cabelo ondulado preto/branco (laterais e traseiro)
- **`Zaigon`** — calça jeans larga, tênis rígidos e jigglebone sutil no gorro (`m_anm.mdl`)

## Estrutura do Repositório

```text
├── addon/doublexxp_pm_pack/    # Addon pronto para copiar para garrysmod/addons/
│   ├── lua/autorun/            # Registro de Playermodels e NPCs (doublexxp_pm_pack.lua)
│   ├── materials/              # Texturas (.vtf), materiais (.vmt) e ícones de NPC (entities/*.png)
│   └── models/                 # Modelos compilados de Player e NPC (.mdl, .vvd, .vtx, .phy)
├── assets/
│   ├── references/             # Imagens de referência
│   └── raw/                    # Malhas 3D brutas (.glb / .fbx)
├── blender/                    # Projetos riggados no Blender
├── source/
│   ├── qc/                     # Arquivos-fonte Source Engine (.qc e .smd)
│   └── textures/               # Texturas-fonte (.tga e configs do vtex)
└── scripts/                    # Automação de rig, exportação e compilação
    ├── build_gmod_model.py     # Rig + export SMD de juniodevolos (Jester)
    ├── build_indy_model.py     # Rig + export SMD da Indy
    ├── build_vickz_model.py    # Rig + export SMD do Vickz
    ├── build_luis_model.py     # Rig + export SMD do Luis
    ├── build_rady_model.py     # Rig + export SMD da Rady
    ├── build_zaigon_model.py   # Rig + export SMD do Zaigon
    └── build_and_install.ps1   # Compila tudo e instala no Garry's Mod
```

## Instalação no Garry's Mod

Copie a pasta `addon/doublexxp_pm_pack` para:

```text
<SteamLibrary>\steamapps\common\GarrysMod\garrysmod\addons\doublexxp_pm_pack
```

- **Playermodels:** segure **`C`** → **Playermodel** → selecione **`juniodevolos`**, **`Indy`**, **`Vickz`**, **`Luis`**, **`Rady`** ou **`Zaigon`** (o contorno preto pode ser ligado/desligado na aba **Bodygroups**).
- **NPCs (Aliados e Hostis):** segure **`Q`** → aba **NPCs** → categoria **`DoubleXXP`**.

## Como Recompilar

```powershell
# Recompilar tudo
.\scripts\build_and_install.ps1

# Recompilar apenas um personagem (com texturas)
.\scripts\build_and_install.ps1 -Target indy -CompileTextures
```
