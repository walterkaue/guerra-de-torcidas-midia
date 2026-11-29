// GRAVACAO-REDES (só no clone do Chat): refaz a trilha de um vídeo num OfflineAudioContext, com os sons do jogo.
// window.renderizar(eventos, duracao) → WAV em base64. eventos: [nome, args, segundo].
import { prepararSom, saidaComAmbiente, tocarApitoEm, tocarBarreiraEm, tocarChuteEm, tocarDefesaEm, tocarLargadaEm, tocarTorcidaEm, tocarTraveEm, variar } from '../jogo/som';
import urlRede from '../jogo/sons/rede.wav?url';

type Ev = [string, unknown[], number];

function wav(buf: AudioBuffer): string {
  const n = buf.length, ch = buf.numberOfChannels, sr = buf.sampleRate;
  const dv = new DataView(new ArrayBuffer(44 + n * ch * 2));
  const w = (o: number, s: string) => { for (let i = 0; i < s.length; i++) dv.setUint8(o + i, s.charCodeAt(i)); };
  w(0, 'RIFF'); dv.setUint32(4, 36 + n * ch * 2, true); w(8, 'WAVE'); w(12, 'fmt ');
  dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, ch, true); dv.setUint32(24, sr, true);
  dv.setUint32(28, sr * ch * 2, true); dv.setUint16(32, ch * 2, true); dv.setUint16(34, 16, true); w(36, 'data'); dv.setUint32(40, n * ch * 2, true);
  let o = 44;
  const dados = [...Array(ch).keys()].map((c) => buf.getChannelData(c));
  for (let i = 0; i < n; i++) for (let c = 0; c < ch; c++) { const v = Math.max(-1, Math.min(1, dados[c][i])); dv.setInt16(o, v < 0 ? v * 0x8000 : v * 0x7fff, true); o += 2; }
  let bin = '';
  const bytes = new Uint8Array(dv.buffer);
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

(window as unknown as Record<string, unknown>).renderizar = async (eventos: Ev[], duracao: number) => {
  const a = new OfflineAudioContext(2, Math.ceil(44100 * duracao), 44100);
  await prepararSom(a);
  const rede = await a.decodeAudioData(await (await fetch(urlRede)).arrayBuffer());
  const tocar: Record<string, (args: unknown[]) => void> = {
    somChute: () => tocarChuteEm(a as unknown as AudioContext),
    somRede: () => { const s = a.createBufferSource(); s.buffer = rede; s.playbackRate.value = variar(1, 0.03); s.connect(saidaComAmbiente(a)); s.start(); },
    somTrave: () => tocarTraveEm(a as unknown as AudioContext),
    somDefesa: (x) => tocarDefesaEm(a as unknown as AudioContext, x[0] as 'encaixou' | 'espalmou'),
    somBarreira: () => tocarBarreiraEm(a as unknown as AudioContext),
    somTorcida: (x) => tocarTorcidaEm(a as unknown as AudioContext, x[0] as 'festa' | 'uuuh'),
    somApito: (x) => tocarApitoEm(a as unknown as AudioContext, !!x[0]),
    somLargada: () => tocarLargadaEm(a as unknown as AudioContext),
    // Cama de torcida (montar2.py, "cama": true): o mesmo ruído filtrado em 900 Hz da "festa" do jogo, sustentado e bem
    // baixo, pela sala do estádio. Serve só para os modos sem som não ficarem em silêncio digital entre as falas.
    somCama: (x) => {
      const dur = Number(x[0]) || duracao;
      const n = Math.ceil(a.sampleRate * (dur + 0.5));
      const buf = a.createBuffer(2, n, a.sampleRate);
      for (let c = 0; c < 2; c++) {
        const d = buf.getChannelData(c);
        let b0 = 0, b1 = 0, b2 = 0;
        for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; b0 = 0.99765 * b0 + w * 0.099046; b1 = 0.963 * b1 + w * 0.2965164; b2 = 0.57 * b2 + w * 1.0526913; d[i] = (b0 + b1 + b2 + w * 0.1848) * 0.2; }
      }
      const src = a.createBufferSource(); src.buffer = buf;
      const filtro = a.createBiquadFilter(); filtro.type = 'bandpass'; filtro.frequency.value = 900; filtro.Q.value = 0.6;
      const g = a.createGain(); const t = a.currentTime;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.1, t + 0.4);
      for (let k = 1; 0.4 + k * 1.7 < dur; k++) g.gain.linearRampToValueAtTime(0.1 * (0.8 + 0.05 * ((k * 7) % 5)), t + 0.4 + k * 1.7); // respira devagar
      src.connect(filtro).connect(g).connect(saidaComAmbiente(a)); src.start(t); src.stop(t + dur);
    },
  };
  const grupos = new Map<number, Ev[]>();
  for (const ev of eventos) {
    const q = Math.round(Math.max(0.01, ev[2]) * 44100 / 128) * 128 / 44100;
    if (q >= duracao) continue;
    grupos.set(q, [...(grupos.get(q) ?? []), ev]);
  }
  for (const [q, evs] of grupos) void a.suspend(q).then(() => { for (const [nome, args] of evs) tocar[nome]?.(args); void a.resume(); });
  const buf = await a.startRendering();
  let pico = 0;
  for (let c = 0; c < buf.numberOfChannels; c++) for (const v of buf.getChannelData(c)) pico = Math.max(pico, Math.abs(v));
  return { wav: wav(buf), pico };
};
(window as unknown as Record<string, unknown>).trilhaPronta = true;
