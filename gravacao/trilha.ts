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
