# Onde é proibido dirigir na praia no Ceará

Mapa interativo dos trechos de praia e das áreas de dunas do Ceará onde o trânsito de veículos é **proibido** ou **permitido**, com a lei e a fonte de cada trecho.

- **Costa do Sol Poente** (mapa de cima): de Caucaia até a divisa com o Piauí.
- **Costa do Sol Nascente** (mapa de baixo): de Aquiraz até a divisa com o Rio Grande do Norte.
- A orla de Fortaleza fica excluída.

Vermelho é proibido, verde é permitido e azul só com bugueiro credenciado. Toque em qualquer trecho para ver a lei que vale ali.

> **Aviso:** mapa aproximado, feito a partir de leis e reportagens públicas (pesquisa de dezembro de 2026). Ele pode estar incompleto ou desatualizado, e os limites dos trechos são estimados. Não substitui a sinalização no local nem a consulta à prefeitura, ao Detran-CE e à SEMA.

## Como publicar no GitHub Pages

1. Crie um repositório **público** no GitHub (por exemplo `mapa-praias-ceara`).
2. Envie todos os arquivos desta pasta: em **Add file → Upload files**, arraste `index.html`, `README.md` e a pasta `dados`.
3. Vá em **Settings → Pages**. Em *Source*, escolha **Deploy from a branch**, depois a branch `main` e a pasta `/ (root)`. Clique em **Save**.
4. Em um ou dois minutos o mapa fica no ar em `https://SEU-USUARIO.github.io/mapa-praias-ceara/`.

O `index.html` é autossuficiente: já traz todos os dados dentro dele e carrega apenas o Leaflet (cdnjs) e a fonte Archivo (Google Fonts).

## Como atualizar os dados

Os trechos, as dunas e as fontes ficam em `dados/data.py`. Para gerar um novo `index.html` depois de editar:

```bash
pip install shapely
curl -L -o dados/mun.json https://raw.githubusercontent.com/tbrugz/geodata-br/master/geojson/geojs-23-mun.json
# rode os comandos a partir da raiz do repositório
python dados/coast.py      # extrai a linha de costa e os municípios costeiros
python dados/build.py      # calcula os trechos e gera mapdata.json
python -c "t=open('dados/tpl.html').read();d=open('dados/mapdata.json').read().replace('</','<\\/');open('index.html','w').write(t.replace('__DATA__',d))"
```

Cada trecho em `data.py` tem nome, município, tipo, coordenadas aproximadas (centro e extensão, ou início e fim), o texto da lei e as fontes.

## Fontes principais

- Diário do Nordeste: lista do Detran-CE de trechos proibidos (2021)
- MPCE/CAOMACE: decretos das unidades de conservação do Ceará
- Leis municipais: Beberibe 1612/2026, Icapuí 1006/2024, Aracati 029/2005 e Decreto 005/2020, Paracuru 2.022/2022, Cruz 580/2017
- ICMBio: credenciamento de transporte no Parque Nacional de Jericoacoara

A lista completa, com links, está no rodapé do mapa.

## Créditos

Limites municipais: IBGE, via [geodata-br](https://github.com/tbrugz/geodata-br). Mapa feito com [Leaflet](https://leafletjs.com).
