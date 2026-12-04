/* Painel "Chuva e cidade": uma linha do tempo fixa (cada coluna é um mês) e
   quatro capítulos que mudam o que ela destaca. Lê window.DADOS, gerado por
   `python -m src.pipeline.painel` a partir da gold. Não faz teste estatístico:
   só mostra os dados que cada hipótese vai usar. */
(() => {
  "use strict";

  const D = window.DADOS;
  const app = document.querySelector(".app");
  if (!D) {
    document.getElementById("sem-dados").hidden = false;
    return;
  }

  // ---------- capítulos (para mudar a ordem, basta reordenar esta lista) ----------
  const CAPITULOS = [
    { id: "dados", sigla: "", nome: "Os dados" },
    { id: "abertura", sigla: "", nome: "Abertura" },
    { id: "h3", sigla: "H3", nome: "Choveu mais, adoeceu mais?" },
    { id: "h1", sigla: "H1", nome: "Alagou, adoeceu?" },
    { id: "h2", sigla: "H2", nome: "Desastre maior, marca maior?" },
  ];

  // ---------- utilitários ----------
  const NS = "http://www.w3.org/2000/svg";
  const MES_CURTO = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  const MES_LONGO = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
    "agosto", "setembro", "outubro", "novembro", "dezembro"];
  const nf = (c) => new Intl.NumberFormat("pt-BR", { minimumFractionDigits: c, maximumFractionDigits: c });
  const f0 = nf(0), f1 = nf(1), f2 = nf(2);
  const pct = (v) => f1.format(v * 100) + "%";
  const taxa = (v) => (v == null ? "—" : v < 10 ? f2.format(v) : f1.format(v));

  const N = D.meses.length;
  const mesCurto = (i) => { const [a, m] = D.meses[i].split("-"); return `${MES_CURTO[m - 1]} ${a}`; };
  const mesLongo = (i) => { const [a, m] = D.meses[i].split("-"); return `${MES_LONGO[m - 1]} de ${a}`; };

  function el(tag, attrs = {}, pai) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "texto") e.textContent = v; else e.setAttribute(k, v);
    }
    if (pai) pai.appendChild(e);
    return e;
  }
  function html(tag, attrs = {}, pai) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "texto") e.textContent = v;
      else if (k === "html") e.innerHTML = v;
      else e.setAttribute(k, v);
    }
    if (pai) pai.appendChild(e);
    return e;
  }
  const geo = (e, y, h) => { e.style.y = `${y}px`; e.style.height = `${Math.max(0, h)}px`; };

  // ---------- estado ----------
  const estado = { cap: 0, mun: 0, fixo: null, defasagem: 0 };
  const mun = () => D.municipios[estado.mun];
  const estacaoDe = (m) => D.estacoes.find((e) => e.cod_ibge === m.cod) || null;
  const temDesastre = (m, i) => m.desastres[i] > 0;
  const desalojadosTotal = (m, i) => m.desalojados[i] + m.desabrigados[i];

  // números citados nos textos, contados nos dados (nada fixo à mão)
  const totalMesesDesastre = D.municipios.reduce((s, m) => s + m.desastres.filter((v) => v > 0).length, 0);
  const semRegistro = D.municipios.filter((m) => !m.desastres.some((v) => v > 0)).map((m) => m.nome);
  const mesesComDesalojados = D.municipios.reduce(
    (s, m) => s + m.desastres.filter((v, i) => v > 0 && desalojadosTotal(m, i) > 0).length, 0);
  // H3: contagens dos grupos (município × ano), só para o texto; as taxas não são comparadas
  const anuais = D.municipios.flatMap((m) => m.anual.acima.map((a, k) => ({ acima: a, casos: m.anual.lepto_casos[k] })));
  const h3Acima = anuais.filter((a) => a.acima);
  const h3AcimaComCaso = h3Acima.filter((a) => a.casos > 0).length;

  // ---------- navegação ----------
  const nav = document.getElementById("capitulos");
  CAPITULOS.forEach((c, k) => {
    const b = html("button", { type: "button" }, nav);
    if (c.sigla) html("span", { class: "sigla", texto: c.sigla }, b);
    html("span", { class: "nome", texto: c.nome }, b);
    b.addEventListener("click", () => irPara(k));
  });

  const barraMun = document.getElementById("municipios");
  html("span", { class: "rotulo", texto: "Município" }, barraMun);
  D.municipios.forEach((m, k) => {
    const b = html("button", { type: "button" }, barraMun);
    html("span", { texto: m.nome }, b);
    const n = m.desastres.filter((v) => v > 0).length;
    if (n) {
      const p = html("span", { class: "pontos", title: `${n} meses com desastre registrado` }, b);
      for (let j = 0; j < n; j++) html("i", {}, p);
    }
    b.addEventListener("click", () => escolherMun(k));
  });

  function irPara(k) {
    estado.cap = (k + CAPITULOS.length) % CAPITULOS.length;
    const c = CAPITULOS[estado.cap];
    app.dataset.cap = c.id;
    history.replaceState(null, "", `#${c.id}`);
    [...nav.children].forEach((b, j) => b.setAttribute("aria-current", j === estado.cap ? "step" : "false"));
    if (c.id === "dados") { desenharDados(); return; }
    // a linha fica escondida no capítulo "Os dados": mede de novo quando volta a aparecer
    if (!L || L.largura !== caixa.clientWidth) { construirLinha(); atualizarLinha(); }
    desenharLente();
  }

  function escolherMun(k, fixo = null) {
    estado.mun = (k + D.municipios.length) % D.municipios.length;
    estado.fixo = fixo;
    [...barraMun.querySelectorAll("button")].forEach((b, j) => b.setAttribute("aria-pressed", String(j === estado.mun)));
    if (L) atualizarLinha();
    if (CAPITULOS[estado.cap].id !== "dados") desenharLente();
  }

  document.addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowRight") { irPara(estado.cap + 1); e.preventDefault(); }
    else if (e.key === "ArrowLeft") { irPara(estado.cap - 1); e.preventDefault(); }
    else if (e.key === "ArrowDown") { escolherMun(estado.mun + 1); e.preventDefault(); }
    else if (e.key === "ArrowUp") { escolherMun(estado.mun - 1); e.preventDefault(); }
    else if (e.key === "Escape") { estado.fixo = null; atualizarCruz(); esconderDica(); }
    else if (e.key === "t" || e.key === "T") { trocarTema(); }
    else if (e.key === "f" || e.key === "F") {
      if (document.fullscreenElement) document.exitFullscreen();
      else document.documentElement.requestFullscreen?.();
    }
  });

  // ---------- tema claro / escuro ----------
  const botaoTema = document.getElementById("tema");
  const ICONE = {
    claro: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>',
    escuro: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  };
  function mostrarBotaoTema() {
    const tema = document.documentElement.dataset.tema;
    botaoTema.innerHTML = `${ICONE[tema]}<span>${tema === "escuro" ? "Claro" : "Escuro"}</span>`;
    botaoTema.setAttribute("aria-label", tema === "escuro" ? "Mudar para o tema claro" : "Mudar para o tema escuro");
  }
  function trocarTema() {
    const novo = document.documentElement.dataset.tema === "escuro" ? "claro" : "escuro";
    document.documentElement.dataset.tema = novo;
    try { localStorage.setItem("painel-tema", novo); } catch (e) { /* arquivo local sem storage: só não lembra */ }
    mostrarBotaoTema();
  }
  botaoTema.addEventListener("click", trocarTema);
  mostrarBotaoTema();

  // ---------- tooltip ----------
  const dica = document.getElementById("tooltip");
  function mostrarDica(conteudo, x, y) {
    dica.innerHTML = conteudo;
    dica.hidden = false;
    const r = dica.getBoundingClientRect();
    const px = x + 16 + r.width > innerWidth ? x - r.width - 16 : x + 16;
    const py = Math.min(Math.max(8, y + 12), innerHeight - r.height - 8);
    dica.style.left = `${px}px`;
    dica.style.top = `${py}px`;
  }
  function esconderDica() { dica.hidden = true; }
  const linhaDica = (cor, txt, sub = "", redondo = false) =>
    `<div class="l"><span class="sw${redondo ? " redondo" : ""}" style="background:var(${cor})"></span>` +
    `<span>${txt}${sub ? `<br><span class="sub">${sub}</span>` : ""}</span></div>`;

  function conteudoMes(i) {
    const m = mun();
    const est = estacaoDe(m);
    const faixa = D.faixas[m.faixa[i]];
    let s = `<b>${mesLongo(i)} · ${m.nome}</b>`;
    s += linhaDica(`--f${m.faixa[i]}`, `Chuva: ${f0.format(m.chuva[i])} mm, ${faixa}`,
      `${MES_CURTO[i % 12]} extremo é acima de ${f0.format(m.p90[i])} mm neste município`);
    if (est) {
      s += est.valido[i]
        ? linhaDica(`--f${est.faixa[i]}`, `Estação ${est.codigo}: ${f0.format(est.chuva[i])} mm, ${D.faixas[est.faixa[i]]}`)
        : linhaDica("--neutro-escuro", `Estação ${est.codigo}: mês com falha na medição`);
    }
    if (temDesastre(m, i)) {
      const pessoas = desalojadosTotal(m, i);
      s += linhaDica("--desastre", `${m.desastres[i] === 1 ? "1 desastre registrado" : `${m.desastres[i]} desastres registrados`}`,
        pessoas ? `${f0.format(pessoas)} pessoas desalojadas ou desabrigadas` : "sem desalojados ou desabrigados", true);
    } else {
      s += linhaDica("--neutro", "Nenhum desastre registrado", "", true);
    }
    s += linhaDica("--lepto", `Leptospirose: ${m.lepto_casos[i]} ${m.lepto_casos[i] === 1 ? "caso" : "casos"}`,
      `${taxa(m.lepto_taxa[i])} por 100 mil habitantes`);
    s += linhaDica("--gastro", `Doenças gastrointestinais: ${f0.format(m.gastro_casos[i])} internações`,
      `${taxa(m.gastro_taxa[i])} por 100 mil · SUS, CID A00–A09`);
    return s;
  }

  // ---------- linha do tempo ----------
  const caixa = document.getElementById("linha");
  const LANES = [
    { id: "chuva", nome: "Chuva", unid: "mm no mês, satélite", h: 92 },
    { id: "estacao", nome: "Estação INMET", unid: "mm medidos", h: 38 },
    { id: "desastre", nome: "Desastres", unid: "Defesa Civil (Atlas)", h: 30 },
    { id: "lepto", nome: "Leptospirose", unid: "casos por 100 mil", h: 56 },
    { id: "gastro", nome: "Doenças gastro.", unid: "internações por 100 mil", h: 56 },
  ];
  const ESQ = 168, DIR = 4, TOPO = 22, GAP = 14, EIXO = 22, RECUO = 20;
  const CHUVA_MAX = Math.max(
    ...D.municipios.flatMap((m) => m.chuva),
    ...D.estacoes.flatMap((e) => e.chuva.filter((v, i) => e.valido[i])));

  let L = null; // geometria e elementos da linha

  function construirLinha() {
    caixa.innerHTML = "";
    const W = caixa.clientWidth;
    const k = Math.min(1.35, Math.max(0.55, (innerHeight - 360) / 620));
    const lanes = LANES.map((l) => ({ ...l, h: Math.round(l.h * k) }));
    let y = TOPO;
    lanes.forEach((l) => { l.y = y; y += l.h + GAP; });
    const H = y - GAP + EIXO;
    const passo = (W - ESQ - DIR) / N;
    const fresta = Math.min(1.5, passo * 0.3);
    const x = (i) => ESQ + i * passo;
    const svg = el("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img",
      "aria-label": "Linha do tempo de 2008 a 2024 com chuva, desastres, leptospirose e doenças gastrointestinais" }, caixa);

    const topoL = lanes[0].y, fimL = lanes.at(-1).y + lanes.at(-1).h;

    // fundo: estação chuvosa de cada ano, jan–mai (H3); bandas de desastre (H1 e H2)
    for (let i = 0; i < N; i += 12) {
      el("rect", { class: "banda-h3", x: x(i), y: topoL - 4, width: passo * 5, height: fimL - topoL + 8 }, svg);
    }
    el("text", { class: "periodo-rot", x: x(0) + 2, y: 13, texto: "jan–mai de cada ano" }, svg);
    const bandas = el("g", {}, svg);

    // eixo dos anos
    for (let i = 0; i < N; i += 12) {
      el("line", { class: "ano-tique", x1: x(i), x2: x(i), y1: fimL + 3, y2: fimL + 8 }, svg);
      el("text", { class: "ano", x: x(i) + passo * 6, y: fimL + 19, "text-anchor": "middle", texto: D.meses[i].slice(0, 4) }, svg);
    }

    const g = {};
    const maxRot = {};
    lanes.forEach((l) => {
      const grp = el("g", { class: `lane lane-${l.id}` }, svg);
      el("text", { class: "rot-nome", x: ESQ - RECUO, y: l.y + 12, "text-anchor": "end", texto: l.nome }, grp);
      const unid = el("text", { class: "rot-unid", x: ESQ - RECUO, y: l.y + 26, "text-anchor": "end", texto: l.unid }, grp);
      if (l.id === "estacao") maxRot.estacao = unid;
      else if (l.id !== "desastre") {
        maxRot[l.id] = el("text", { class: "rot-max", x: ESQ - RECUO, y: l.y + l.h, "text-anchor": "end" }, grp);
        if (l.h < 48) maxRot[l.id].style.display = "none"; // sem espaço: o valor fica no tooltip
      }
      el("line", { class: "base", x1: ESQ, x2: W - DIR, y1: l.y + l.h, y2: l.y + l.h }, grp);
      g[l.id] = grp;
    });

    // barras: criadas uma vez; trocar de município só muda a altura (com transição)
    const barras = {};
    for (const id of ["chuva", "estacao", "lepto", "gastro"]) {
      barras[id] = [];
      for (let i = 0; i < N; i++) {
        const r = el("rect", { class: `b b-${id}`, x: x(i) + fresta / 2, width: Math.max(1, passo - fresta), rx: Math.min(1.5, passo / 3) }, g[id]);
        barras[id].push(r);
      }
    }
    const invalidos = el("g", {}, g.estacao);
    const vazioEst = el("text", { class: "vazio", x: ESQ + 8, y: 0, texto: "Sem estação do INMET neste município" }, g.estacao);
    const pontos = el("g", {}, g.desastre);

    const cruz = el("line", { class: "cruz", y1: topoL - 6, y2: fimL + 2, visibility: "hidden" }, svg);
    const fixo = el("line", { class: "fixo", y1: topoL - 6, y2: fimL + 2, visibility: "hidden" }, svg);
    const captura = el("rect", { class: "captura", x: ESQ, y: 0, width: W - ESQ - DIR, height: fimL + 4 }, svg);

    const indice = (ev) => {
      const r = svg.getBoundingClientRect();
      return Math.min(N - 1, Math.max(0, Math.floor((ev.clientX - r.left - ESQ) / passo)));
    };
    captura.addEventListener("mousemove", (ev) => {
      const i = indice(ev);
      cruz.setAttribute("x1", x(i) + passo / 2); cruz.setAttribute("x2", x(i) + passo / 2);
      cruz.setAttribute("visibility", "visible");
      mostrarDica(conteudoMes(i), ev.clientX, ev.clientY);
    });
    captura.addEventListener("mouseleave", () => {
      cruz.setAttribute("visibility", "hidden");
      esconderDica();
    });
    captura.addEventListener("click", (ev) => {
      const i = indice(ev);
      estado.fixo = estado.fixo === i ? null : i;
      atualizarCruz();
      if (CAPITULOS[estado.cap].id === "h2") desenharLente();
    });

    L = { largura: W, svg, lanes: Object.fromEntries(lanes.map((l) => [l.id, l])), x, passo, barras, bandas, pontos,
      invalidos, vazioEst, maxRot, cruz, fixo, topoL, fimL };
  }

  function atualizarLinha() {
    if (!L) return;
    const m = mun();
    const est = estacaoDe(m);
    const { lanes, barras, x, passo } = L;

    // chuva: escala comum a todos os municípios (mesma unidade física)
    const lc = lanes.chuva;
    m.chuva.forEach((v, i) => {
      const h = (v / CHUVA_MAX) * lc.h;
      const r = barras.chuva[i];
      r.setAttribute("class", `b b-chuva f${m.faixa[i]}${i % 12 < 5 ? " jm" : ""}`);
      geo(r, lc.y + lc.h - h, h);
    });
    L.maxRot.chuva.textContent = `até ${f0.format(CHUVA_MAX)}`;

    // estação: mesma escala da chuva, para comparar com o satélite
    const le = lanes.estacao;
    L.invalidos.innerHTML = "";
    L.vazioEst.setAttribute("y", le.y + le.h / 2 + 4);
    L.vazioEst.style.display = est ? "none" : "";
    L.maxRot.estacao.textContent = est ? `${est.codigo}, mm medidos` : "mm medidos";
    for (let i = 0; i < N; i++) {
      const r = barras.estacao[i];
      if (est && est.valido[i]) {
        const h = (est.chuva[i] / CHUVA_MAX) * le.h;
        r.setAttribute("class", `b b-estacao f${est.faixa[i]}`);
        geo(r, le.y + le.h - h, h);
      } else {
        geo(r, le.y + le.h, 0);
        if (est) el("rect", { class: "invalido", x: x(i) + 0.5, y: le.y + le.h - 3, width: Math.max(1, passo - 1), height: 3 }, L.invalidos);
      }
    }

    // saúde: escala do município (as taxas variam muito entre eles)
    const marca = new Set(), janela = new Set();
    m.desastres.forEach((v, i) => {
      if (!v) return;
      [i, i + 1].forEach((j) => marca.add(j));
      [i, i + 1, i + 2, i + 3].forEach((j) => janela.add(j));
    });
    for (const [id, serie] of [["lepto", m.lepto_taxa], ["gastro", m.gastro_taxa]]) {
      const l = lanes[id];
      const max = Math.max(...serie.filter((v) => v != null), id === "lepto" ? 0.5 : 5);
      serie.forEach((v, i) => {
        const h = ((v || 0) / max) * l.h;
        const r = barras[id][i];
        r.setAttribute("class", `b b-${id}${marca.has(i) ? " par" : ""}${janela.has(i) ? " janela" : ""}`);
        geo(r, l.y + l.h - h, h);
      });
      L.maxRot[id].textContent = `até ${taxa(max)}`;
    }

    // desastres e bandas
    L.pontos.innerHTML = "";
    L.bandas.innerHTML = "";
    const ld = lanes.desastre;
    const cy = ld.y + ld.h / 2;
    if (!m.desastres.some((v) => v > 0)) {
      el("text", { class: "vazio", x: ESQ + 8, y: cy + 4, texto: "Nenhum desastre hidrológico registrado no Atlas de 2008 a 2024" }, L.pontos);
    }
    m.desastres.forEach((v, i) => {
      if (!v) return;
      const cx = x(i) + passo / 2;
      el("rect", { class: "banda-h1", x: x(i), y: L.topoL - 4, width: passo * Math.min(2, N - i), height: L.fimL - L.topoL + 8 }, L.bandas);
      el("rect", { class: "banda-h2", x: x(i), y: L.topoL - 4, width: passo * Math.min(4, N - i), height: L.fimL - L.topoL + 8 }, L.bandas);
      el("circle", { class: "ponto-desastre", cx, cy, r: v > 1 ? 7 : 5.5 }, L.pontos);
      const pessoas = desalojadosTotal(m, i);
      if (pessoas) {
        const rot = `${f0.format(pessoas)} fora de casa`;
        const larg = rot.length * 6 + 14;
        const livre = (de, ate) => !m.desastres.some((w, j) => w > 0 && j !== i && x(j) + passo / 2 > de && x(j) + passo / 2 < ate);
        if (cx + larg < x(N) && livre(cx, cx + larg)) {
          el("text", { class: "rot-desastre", x: cx + 10, y: cy + 4, texto: rot }, L.pontos);
        } else if (cx - larg > ESQ && livre(cx - larg, cx)) {
          el("text", { class: "rot-desastre", x: cx - 10, y: cy + 4, "text-anchor": "end", texto: rot }, L.pontos);
        }
      }
    });
    atualizarCruz();
  }

  function atualizarCruz() {
    if (!L) return;
    if (estado.fixo == null) { L.fixo.setAttribute("visibility", "hidden"); return; }
    const cx = L.x(estado.fixo) + L.passo / 2;
    L.fixo.setAttribute("x1", cx); L.fixo.setAttribute("x2", cx);
    L.fixo.setAttribute("visibility", "visible");
  }

  // ---------- lente: texto e gráfico de cada capítulo ----------
  const texto = document.getElementById("texto");
  const grafico = document.getElementById("grafico");

  const TEXTOS = {
    abertura: () => `
      <p class="kicker">Pergunta da pesquisa</p>
      <h1 class="pergunta-titulo">Na Região Metropolitana de Belém, entre 2008 e 2024, como a ocorrência de
      chuvas extremas e de desastres hidrológicos (alagamentos, inundações e enxurradas) se relaciona com a
      leptospirose e as internações por doenças gastrointestinais?</h1>
      <p class="abertura-sub">Na linha do tempo abaixo, cada coluna é um mês. De cima para baixo: quanto choveu, se a Defesa
      Civil registrou alagamento e como estavam a leptospirose e as internações por doenças gastrointestinais.
      Cada hipótese vai olhar uma parte dessa linha.</p>`,
    h3: () => `
      <p class="kicker">H3 · Estação chuvosa e leptospirose</p>
      <h2>Ano mais chuvoso, ano com mais leptospirose?</h2>
      <p class="hipotese">Nos anos em que a estação chuvosa foi acima do normal, a leptospirose teve mais casos no total.</p>
      <dl>
        <dt>Sustenta se</dt><dd>a taxa do ano é maior nos anos de estação acima do normal e acompanha a chuva da estação.</dd>
        <dt>Refuta se</dt><dd>a taxa é igual ou menor nesses anos, ou não acompanha a chuva.</dd>
      </dl>
      <p class="nota"><b>Estação chuvosa:</b> chuva de janeiro a maio, comparada com os outros anos do mesmo município.</p>
      <p class="nota"><b>Cuidado:</b> só 17 anos por município. O grupo acima do normal tem ${h3Acima.length} município × ano,
      ${h3AcimaComCaso} com algum caso.</p>
      <p class="nota"><b>Por que mudou:</b> formulada depois de olharmos os dados, no lugar da H3 inicial
      (chuva extrema em 2017–2024), que segue registrada.</p>
      <p class="nota"><b>Próximo passo:</b> ver se a chuva da estação e a taxa do ano sobem juntas.</p>`,
    h1: () => `
      <p class="kicker">H1 · Alagamento e leptospirose</p>
      <h2>Quando alaga, aparece mais leptospirose?</h2>
      <p class="hipotese">Nos meses com alagamento registrado, há mais leptospirose no mesmo mês e no mês seguinte.</p>
      <dl>
        <dt>Sustenta se</dt><dd>com a mesma faixa de chuva, os meses com registro têm taxa maior que os sem registro.</dd>
        <dt>Refuta se</dt><dd>a taxa é igual ou menor. Aí a chuva sozinha já explicaria os casos.</dd>
      </dl>
      <p class="nota"><b>Por que o mês seguinte:</b> a doença leva algumas semanas para aparecer depois do contato com a água.</p>
      <p class="nota"><b>Cuidado:</b> em 17 anos, só ${totalMesesDesastre} meses tiveram alagamento registrado na RMB,
      e ${semRegistro.length} municípios não têm nenhum (${semRegistro.join(", ")}). Com menos de 5 meses
      num grupo, a regra da equipe considera a comparação inconclusiva.</p>
      <p class="nota"><b>Próximo passo:</b> comparar as taxas dentro de cada faixa de chuva, com e sem registro.</p>`,
    h2: () => `
      <p class="kicker">H2 · Gravidade e repetição</p>
      <h2>Desastre maior deixa marca maior?</h2>
      <p class="hipotese">Quando o desastre tira mais gente de casa, ou se repete em meses próximos,
      as doenças demoram mais para baixar.</p>
      <dl>
        <dt>Sustenta se</dt><dd>depois desses eventos, leptospirose e doenças gastrointestinais ficam acima do normal por mais meses do que depois de eventos isolados e leves.</dd>
        <dt>Refuta se</dt><dd>a duração é parecida nos dois grupos.</dd>
      </dl>
      <p class="nota"><b>Cuidado:</b> só ${mesesComDesalojados} meses com desastre tiveram desalojados ou
      desabrigados. Com tão poucos casos, o painel mostra os eventos um a um. Os critérios de "grave" e
      "repetido" ainda estão em discussão na equipe.</p>
      <p class="nota"><b>Próximo passo:</b> contar, para cada evento, quantos dos meses seguintes ficaram acima do normal e comparar os grupos.</p>`,
  };

  function desenharLente() {
    const id = CAPITULOS[estado.cap].id;
    texto.innerHTML = TEXTOS[id]();
    grafico.innerHTML = "";
    if (id === "abertura") comoLer(texto); // na abertura, tudo fica num cartão só
    else ({ h3: graficoH3, h1: graficoH1, h2: graficoH2 })[id]();
  }

  function comoLer(destino) {
    const c = html("div", { class: "como-ler" }, destino);
    const faixas = html("div", {}, c);
    html("h3", { texto: "Cor da chuva" }, faixas);
    html("div", { class: "escala-faixas", html: [0, 1, 2, 3].map((k) => `<span style="background:var(--f${k})"></span>`).join("") }, faixas);
    html("div", { class: "escala-rot", html: D.faixas.map((f) => `<span>${f}</span>`).join("") }, faixas);
    html("p", { class: "nota", texto: "A cor compara o mês com o mesmo mês dos outros anos. Assim, março chuvoso não vira extremo só por ser março." }, faixas);

    const desastre = html("div", {}, c);
    html("h3", { texto: "Desastres" }, desastre);
    html("p", { html: `<span class="sw redondo" style="background:var(--desastre)"></span> Mês com alagamento, inundação ou enxurrada registrado pela Defesa Civil no Atlas Digital de Desastres.` }, desastre);

    const saude = html("div", {}, c);
    html("h3", { texto: "Saúde" }, saude);
    html("p", { html: `<span class="sw" style="background:var(--lepto)"></span> Casos confirmados de leptospirose (SINAN).<br>
      <span class="sw" style="background:var(--gastro)"></span> Internações pelo SUS por doenças gastrointestinais infecciosas (SIH, CID A00–A09).<br>
      As duas em taxa por 100 mil habitantes, para comparar cidades de tamanhos diferentes.` }, saude);

    const uso = html("div", {}, c);
    html("h3", { texto: "Navegar" }, uso);
    html("p", { html: `Passe o mouse num mês para ver os números. Clique para fixar o mês.<br>
      Os pontos laranja ao lado do nome do município contam os meses com desastre.` }, uso);
  }

  // H3: chuva de jan–mai e leptospirose no ano, do município escolhido (dois painéis, um eixo de anos)
  const CHUVA_EST_MAX = Math.max(...D.municipios.flatMap((m) => m.anual.chuva));
  function graficoH3() {
    const m = mun(), a = m.anual, n = a.anos.length;
    const cab = html("div", { class: "cabeca" }, grafico);
    html("div", { class: "legenda", html:
      `<span><span class="sw" style="background:var(--realce);box-shadow:inset 0 0 0 1px var(--fio)"></span>ano com estação acima do normal ou extrema</span>
       <span>${m.nome} · clique em outro município para trocar</span>` }, cab);

    const W = grafico.clientWidth - 4;
    const H = Math.max(240, grafico.clientHeight - 46);
    const esq = 150, dir = 6, topo = 6, eixo = 22, vao = 24;
    const alt = (H - topo - eixo - vao) / 2;
    const passo = (W - esq - dir) / n;
    const X = (k) => esq + k * passo;
    const larg = Math.min(34, passo * 0.62);
    const svg = el("svg", { width: W, height: H }, grafico);
    const y1 = topo, y2 = topo + alt + vao, base1 = y1 + alt, base2 = y2 + alt;
    const lmax = Math.max(0.5, ...a.lepto_taxa);

    a.acima.forEach((v, k) => {
      if (v) el("rect", { class: "banda-ano", x: X(k) + 2, y: y1 - 4, width: passo - 4, height: base2 - y1 + 8, rx: 5 }, svg);
    });

    const rotulo = (y, nome, unid, max) => {
      el("text", { class: "rot-nome", x: esq - 18, y: y + 12, "text-anchor": "end", texto: nome }, svg);
      el("text", { class: "rot-unid", x: esq - 18, y: y + 26, "text-anchor": "end", texto: unid }, svg);
      el("text", { class: "rot-max", x: esq - 18, y: y + alt, "text-anchor": "end", texto: max }, svg);
    };
    rotulo(y1, "Chuva jan–mai", "mm, satélite", `até ${f0.format(CHUVA_EST_MAX)}`);
    rotulo(y2, "Leptospirose", "no ano, por 100 mil", `até ${taxa(lmax)}`);
    el("line", { class: "base", x1: esq, x2: W - dir, y1: base1, y2: base1 }, svg);
    el("line", { class: "base", x1: esq, x2: W - dir, y1: base2, y2: base2 }, svg);

    a.anos.forEach((ano, k) => {
      const cx = X(k) + passo / 2;
      const hc = (a.chuva[k] / CHUVA_EST_MAX) * (alt - 4);
      el("rect", { class: `b-chuva f${a.faixa[k]}`, x: cx - larg / 2, y: base1 - hc, width: larg, height: hc, rx: 3 }, svg);
      const hl = (a.lepto_taxa[k] / lmax) * (alt - 4);
      if (hl > 0) el("rect", { class: "b-lepto", x: cx - larg / 2, y: base2 - hl, width: larg, height: hl, rx: 3 }, svg);
      else el("text", { class: "rot-peq", x: cx, y: base2 - 4, "text-anchor": "middle", texto: "0" }, svg);
      el("text", { class: "ano", x: cx, y: base2 + 16, "text-anchor": "middle",
        texto: passo < 38 ? `’${String(ano).slice(2)}` : ano }, svg);

      const alvo = el("rect", { class: "alvo", x: X(k), y: 0, width: passo, height: H }, svg);
      alvo.addEventListener("mousemove", (ev) => mostrarDica(
        `<b>${m.nome} · ${ano}</b><span class="sub">estação ${D.faixas[a.faixa[k]]}</span><br>` +
        linhaDica(`--f${a.faixa[k]}`, `Chuva de jan a mai: ${f0.format(a.chuva[k])} mm`,
          `normal neste município: ${f0.format(a.p25)} a ${f0.format(a.p75)} mm`) +
        linhaDica("--lepto", `Leptospirose no ano: ${a.lepto_casos[k]} ${a.lepto_casos[k] === 1 ? "caso" : "casos"}`,
          `${taxa(a.lepto_taxa[k])} por 100 mil`), ev.clientX, ev.clientY));
      alvo.addEventListener("mouseleave", esconderDica);
    });
  }

  // H1: taxa de leptospirose por faixa de chuva, meses com e sem registro
  function graficoH1() {
    const cab = html("div", { class: "cabeca" }, grafico);
    html("div", { class: "legenda", html:
      `<span><span class="sw redondo" style="background:var(--desastre)"></span>mês com alagamento registrado</span>
       <span><span class="sw redondo" style="background:var(--neutro-escuro);opacity:.5"></span>mês sem registro</span>
       <span>Todos os municípios da RMB</span>` }, cab);
    const alt = html("div", { class: "alternar", role: "group", "aria-label": "Mês da taxa" }, cab);
    ["No mesmo mês", "No mês seguinte"].forEach((t, k) => {
      const b = html("button", { type: "button", texto: t, "aria-pressed": String(estado.defasagem === k) }, alt);
      b.addEventListener("click", () => { estado.defasagem = k; desenharLente(); });
    });

    const pts = [];
    D.municipios.forEach((m, km) => {
      for (let i = 0; i < N; i++) {
        const j = i + estado.defasagem;
        if (j >= N || m.lepto_taxa[j] == null) continue;
        pts.push({ km, i, f: m.faixa[i], com: temDesastre(m, i), v: m.lepto_taxa[j], casos: m.lepto_casos[j] });
      }
    });

    const W = grafico.clientWidth - 4;
    const H = Math.max(220, grafico.clientHeight - 46);
    const esq = 44, base = 72, topo = 24;
    const vmax = Math.max(...pts.map((p) => p.v));
    const Y = (v) => topo + (1 - Math.sqrt(v / vmax)) * (H - topo - base);
    const svg = el("svg", { width: W, height: H }, grafico);

    [0, 0.25, 1, 2, 4].filter((t) => t <= vmax).forEach((t) => {
      el("line", { class: "grade", x1: esq, x2: W, y1: Y(t), y2: Y(t) }, svg);
      el("text", { class: "rot-peq", x: esq - 6, y: Y(t) + 4, "text-anchor": "end", texto: f2.format(t).replace(",00", "") }, svg);
    });
    el("text", { class: "rot-peq", x: 0, y: 10, texto: "Leptospirose, casos por 100 mil (eixo comprimido no alto)" }, svg);

    const larg = (W - esq) / 4;
    const ruido = (n) => { const s = Math.sin(n * 12.9898) * 43758.5453; return s - Math.floor(s); };
    const selCod = mun().cod;
    for (let f = 0; f < 4; f++) {
      const x0 = esq + f * larg;
      el("rect", { x: x0 + larg * 0.12, y: H - 14, width: 10, height: 10, rx: 2, style: `fill:var(--f${f})` }, svg);
      el("text", { class: "rot-linha forte", x: x0 + larg * 0.12 + 16, y: H - 5, texto: `Chuva ${D.faixas[f]}` }, svg);
      [false, true].forEach((com, lado) => {
        const grupo = pts.filter((p) => p.f === f && p.com === com);
        const cx = x0 + larg * (lado ? 0.68 : 0.3);
        const meia = larg * 0.14;
        el("text", { class: "rot-peq", x: cx, y: H - base + 16, "text-anchor": "middle",
          texto: `${com ? "com" : "sem"} registro` }, svg);
        el("text", { class: "rot-peq", x: cx, y: H - base + 30, "text-anchor": "middle",
          texto: `${grupo.length} ${grupo.length === 1 ? "mês" : "meses"}` }, svg);
        if (com && grupo.length < 5) {
          el("text", { class: "rot-peq", x: cx, y: H - base + 43, "text-anchor": "middle", texto: "menos de 5" }, svg);
        }
        grupo.forEach((p, n) => {
          const cxp = cx + (ruido(p.km * 1000 + p.i) - 0.5) * 2 * (com ? meia * 0.6 : meia);
          if (!com) { el("circle", { class: "d-sem", cx: cxp, cy: Y(p.v), r: 2 }, svg); return; }
          const m = D.municipios[p.km];
          const c = el("circle", { class: `d-com${m.cod === selCod ? " sel" : ""}`, cx: cxp, cy: Y(p.v), r: 6 }, svg);
          const j = p.i + estado.defasagem;
          c.addEventListener("mousemove", (ev) => mostrarDica(
            `<b>${m.nome} · ${mesLongo(p.i)}</b>Alagamento registrado, chuva ${D.faixas[f]}<br>` +
            `Leptospirose ${estado.defasagem ? `em ${mesLongo(j)}` : "no mesmo mês"}: ${p.casos} ${p.casos === 1 ? "caso" : "casos"}, ${taxa(p.v)} por 100 mil`,
            ev.clientX, ev.clientY));
          c.addEventListener("mouseleave", esconderDica);
          c.addEventListener("click", () => escolherMun(p.km, p.i));
        });
      });
    }
  }

  // H2: uma ficha por mês com desastre, mostrando t a t+3
  function graficoH2() {
    const cab = html("div", { class: "cabeca" }, grafico);
    html("div", { class: "legenda", html:
      `<span><span class="sw" style="background:var(--lepto)"></span>leptospirose</span>
       <span><span class="sw" style="background:var(--gastro)"></span>doenças gastrointestinais</span>
       <span>mês do desastre e os 3 seguintes · traço: o normal daquele mês · barra clara: abaixo do normal</span>` }, cab);

    const eventos = [];
    D.municipios.forEach((m, km) => m.desastres.forEach((v, i) => {
      if (!v) return;
      eventos.push({ km, i, pessoas: desalojadosTotal(m, i), repetido: m.desastres_3m[i] > 1 });
    }));
    const grupos = [
      { titulo: "Com gente fora de casa ou repetido nos 2 meses anteriores", lista: eventos.filter((e) => e.pessoas > 0 || e.repetido) },
      { titulo: "Isolado e sem desalojados", lista: eventos.filter((e) => !(e.pessoas > 0 || e.repetido)) },
    ];
    for (const gr of grupos) {
      const bloco = html("div", { class: "grupo-fichas" }, grafico);
      html("h3", { texto: `${gr.titulo} · ${gr.lista.length}` }, bloco);
      const fichas = html("div", { class: "fichas" }, bloco);
      gr.lista.forEach((e) => fichas.appendChild(ficha(e)));
    }
  }

  function ficha(e) {
    const m = D.municipios[e.km];
    const sel = e.km === estado.mun && estado.fixo === e.i;
    const b = html("button", { type: "button", class: "ficha", "aria-pressed": String(sel) });
    html("span", { class: "quem", texto: m.nome }, b);
    html("span", { class: "quando", texto: mesCurto(e.i) }, b);
    const tags = html("div", { class: "tags" }, b);
    if (e.pessoas) html("span", { class: "tag", texto: `${f0.format(e.pessoas)} fora de casa` }, tags);
    if (e.repetido) html("span", { class: "tag", texto: "repetido" }, tags);

    const W = 90, H = 40, esq = 0, larg = W / 4;
    const svg = el("svg", { viewBox: `-2 0 ${W + 4} ${H + 12}`, width: "100%", preserveAspectRatio: "xMidYMid meet" }, b);
    const series = [["lepto", m.lepto_taxa, m.lepto_mediana_mes], ["gastro", m.gastro_taxa, m.gastro_mediana_mes]];
    series.forEach(([id, valores, medianas], r) => {
      const y0 = r * (H / 2), h = H / 2 - 5;
      const janela = [0, 1, 2, 3].map((k) => e.i + k).filter((j) => j < N);
      const max = Math.max(...janela.flatMap((j) => [valores[j] || 0, medianas[j] || 0]), 1e-9);
      janela.forEach((j, k) => {
        const v = valores[j] || 0, md = medianas[j] || 0;
        const bh = (v / max) * h;
        const bx = esq + k * larg + 4, bw = larg - 8;
        el("rect", { class: `m-${id}${v <= md ? " m-fraco" : ""}`, x: bx, y: y0 + h - bh, width: bw, height: Math.max(bh, 0.5), rx: 1.5 }, svg);
        const my = y0 + h - (md / max) * h;
        el("line", { class: "m-mediana", x1: bx - 3, x2: bx + bw + 3, y1: my, y2: my }, svg);
      });
    });
    ["mês", "+1", "+2", "+3"].forEach((t, k) => el("text", { class: "rot-peq", x: k * larg + larg / 2, y: H + 10, "text-anchor": "middle", texto: t }, svg));

    b.addEventListener("mousemove", (ev) => {
      const linhas = [0, 1, 2, 3].map((k) => e.i + k).filter((j) => j < N).map((j) =>
        `${mesCurto(j)}: lepto ${taxa(m.lepto_taxa[j])} (normal ${taxa(m.lepto_mediana_mes[j])}) · gastro ${taxa(m.gastro_taxa[j])} (normal ${taxa(m.gastro_mediana_mes[j])})`);
      const n = m.desastres[e.i];
      mostrarDica(`<b>${m.nome} · ${mesLongo(e.i)}</b><span class="sub">${n > 1 ? `${n} eventos no mês · ` : ""}por 100 mil habitantes</span><br>${linhas.join("<br>")}`, ev.clientX, ev.clientY);
    });
    b.addEventListener("mouseleave", esconderDica);
    b.addEventListener("click", () => escolherMun(e.km, e.i));
    return b;
  }

  // ---------- capítulo "Os dados": fontes, camadas e o tamanho da limpeza ----------
  const capDados = document.getElementById("cap-dados");
  const SETA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';

  function desenharDados() {
    if (capDados.childElementCount) return; // não muda com o município: desenha uma vez
    const P = D.pipeline;
    const gb = (P.bronze.bytes / 1e9).toLocaleString("pt-BR", { maximumFractionDigits: 1 });

    const topo = html("div", { class: "dados-topo cartao" }, capDados);
    html("p", { class: "kicker", texto: "Antes do tema: de onde vêm os dados" }, topo);
    html("h1", { texto: "Cinco fontes públicas e a população do IBGE, ligadas pelo código do município e pelo mês." }, topo);
    html("p", { texto: "Tudo sai de arquivos abertos e passa por três camadas. Qualquer pessoa pode rodar o caminho do zero e chegar às mesmas tabelas." }, topo);

    const fluxo = html("div", { class: "fluxo" }, capDados);
    const seta = () => html("div", { class: "seta", "aria-hidden": "true", html: SETA }, fluxo);

    const fontes = html("div", { class: "etapa cartao" }, fluxo);
    html("h2", { texto: "Fontes" }, fontes);
    const lista = html("div", { class: "fontes-lista" }, fontes);
    const grupo = (titulo, cores, texto) => {
      const g = html("div", { class: "fonte-grupo" }, lista);
      html("h3", { html: cores.map((c) => `<i class="marca-cor" style="background:var(${c})"></i>`).join("") + titulo }, g);
      html("p", { html: texto }, g);
    };
    grupo("Chuva", ["--f2"], "<b>CHIRPS</b> (satélite) cobre todos os municípios. <b>INMET</b> (estações de Belém e Castanhal) confere o satélite.");
    grupo("Saúde", ["--lepto", "--gastro"], "<b>SINAN</b>: casos confirmados de leptospirose. <b>SIH</b>: internações pelo SUS.");
    grupo("Desastres", ["--desastre"], "<b>Atlas Digital de Desastres</b>, da Defesa Civil.");
    grupo("População", ["--neutro-escuro"], "<b>IBGE</b>: transforma casos em taxa por 100 mil, para comparar cidades de tamanhos diferentes.");

    seta();
    const bronze = html("div", { class: "etapa cartao" }, fluxo);
    html("h2", { texto: "Bronze" }, bronze);
    html("p", { class: "papel", texto: "Baixa tudo como veio da fonte." }, bronze);
    html("div", { class: "grande", html: `${f0.format(P.bronze.arquivos)}<small>arquivos</small>` }, bronze);
    html("p", { class: "det", texto: `${gb} GB, em cerca de 20 minutos. Cada arquivo fica registrado com a sua impressão digital (hash).` }, bronze);

    seta();
    const silver = html("div", { class: "etapa cartao" }, fluxo);
    html("h2", { texto: "Silver" }, silver);
    html("p", { class: "papel", texto: "Limpa e padroniza." }, silver);
    html("div", { class: "grande", html: `${f0.format(P.silver.tabelas)}<small>tabelas</small>` }, silver);
    html("p", { class: "det", texto: "Menos de um minuto. Todas com a mesma chave: código IBGE do município e mês." }, silver);

    seta();
    const gold = html("div", { class: "etapa cartao destaque" }, fluxo);
    html("h2", { texto: "Gold" }, gold);
    html("p", { class: "papel", texto: "Monta uma tabela para cada hipótese." }, gold);
    html("div", { class: "grande", html: `${f0.format(P.gold.tabelas.length)}<small>tabelas</small>` }, gold);
    html("p", { class: "det", texto: "Com dicionário de dados e o mapa que liga cada tabela à sua hipótese. É o que o resto deste painel mostra." }, gold);

    const base = html("div", { class: "dados-base" }, capDados);

    const limpeza = html("div", { class: "cartao" }, base);
    html("h2", { texto: "O tamanho da limpeza" }, limpeza);
    html("p", { class: "papel", texto: "Quanto entra de cada fonte e quanto fica para o nosso recorte." }, limpeza);
    const funis = html("div", { class: "funis" }, limpeza);
    P.funis.forEach((f) => {
      const d = html("div", { class: "funil" }, funis);
      html("div", { class: "fonte", texto: f.fonte }, d);
      const r1 = html("div", { class: "rot" }, d);
      html("b", { texto: f0.format(f.antes) }, r1);
      html("span", { texto: f.antes_txt }, r1);
      html("div", { class: "barra" }, d);
      const fica = html("div", { class: "barra fica" }, d);
      fica.style.width = `${(f.depois / f.antes) * 100}%`;
      fica.style.background = `var(--${f.cor})`;
      const r2 = html("div", { class: "rot" }, d);
      const p = f.depois / f.antes;
      html("b", { html: `${f0.format(f.depois)}<small>${p < 0.001 ? "menos de 0,1%" : pct(p)}</small>` }, r2);
      html("span", { texto: f.depois_txt }, r2);
    });

  }

  // ---------- início ----------
  let espera;
  addEventListener("resize", () => {
    clearTimeout(espera);
    espera = setTimeout(() => {
      if (CAPITULOS[estado.cap].id === "dados") { L = null; return; } // reconstrói ao sair do capítulo
      construirLinha(); atualizarLinha(); desenharLente();
    }, 150);
  });

  const inicio = CAPITULOS.findIndex((c) => `#${c.id}` === location.hash);
  escolherMun(D.municipios.findIndex((m) => m.nome === "Belém"));
  irPara(inicio >= 0 ? inicio : 0);
})();
