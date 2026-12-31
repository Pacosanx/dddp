export const fields = ['access', 'roles', 'environment', 'media', 'connections'];
export const normalize = (value) => String(value).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
// Each language has its own synonyms, ignored words and terms that must match a whole word.
const languages = {
  es: {
    aliases: {free:'gratis',paid:'pago',generator:'generador',online:'navegador',gradiente:'gradientes',gradient:'gradientes',gradients:'gradientes',scanning:'escaneo',tracking:'trackeo',trackear:'trackeo'},
    filler: new Set(['el','la','los','las','un','una','unos','unas','de','del','a','al','y','en','con','por','para','que','como','hacer','quiero','herramienta','herramientas']),
    wholeWords: new Set(['ia'])
  },
  en: {
    aliases: {gratis:'free',colour:'color',colours:'color',colors:'color',visualisation:'visualization',images:'image',pictures:'image',picture:'image',photos:'photo',videos:'video',gradients:'gradient',patterns:'pattern',textures:'texture',effects:'effect',filters:'filter',shaders:'shader',animations:'animation',sounds:'sound',fonts:'font',models:'model',logos:'logo',websites:'website',scanner:'scan',modelling:'modeling'},
    filler: new Set(['the','a','an','of','to','and','or','in','on','with','by','for','from','into','that','how','i','my','want','make','tool','tools']),
    wholeWords: new Set(['ai','free'])
  }
};
export function matchTool(tool, state, ignoreCategory = false, lang = 'es') {
  const { aliases, filler, wholeWords } = languages[lang];
  if (!ignoreCategory && state.category && tool.category !== state.category) return false;
  if (state.favorites === 'only' && tool.paco_favorite !== true) return false;
  for (const field of fields) if (state[field] && !tool[field].includes(state[field])) return false;
  const haystack = normalize([tool.name, tool.description, tool.note, tool.category, tool.tags, ...(tool.capabilities || []), ...(tool.search_terms || []), ...fields.flatMap(f => tool[f])].join(' '));
  return normalize(state.q || '').trim().split(/\s+/).filter(term => term && !filler.has(term)).map(t => aliases[t] || t).every(term => wholeWords.has(term) ? haystack.split(/[^a-z0-9]+/).includes(term) : haystack.includes(term));
}
