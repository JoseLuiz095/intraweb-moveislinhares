/* Datas verificadas em fontes oficiais para 2026. Não são calendário de funcionamento do comércio.
   Os municípios são apenas os verificados, não há garantia de cobertura total de filiais ou alterações posteriores. */
const rows2026 = [
 ['aracruz-0403','04-03','Emancipação política de Aracruz','Aracruz - ES','Decreto municipal nº 50.317/2025, calendário 2026','https://aracruz.es.gov.br/pagina/funcionamento-das-reparticoes-publicas-da-administracao-direta-e-autarquias-de-aracruz-39'],
 ['aracruz-0624','06-24','São João Batista, padroeiro','Aracruz - ES','Decreto municipal nº 50.317/2025, calendário 2026','https://aracruz.es.gov.br/pagina/funcionamento-das-reparticoes-publicas-da-administracao-direta-e-autarquias-de-aracruz-39'],
 ['sooretama-0331','03-31','Aniversário de Sooretama','Sooretama - ES','Lei municipal nº 412/2005; Decreto nº 2.007/2025','https://www.sooretama.es.gov.br/uploads/documento/20251223145711-decreto-n2007-2025.pdf'],
 ['sooretama-0604','06-04','Corpus Christi','Sooretama - ES','Lei municipal nº 893/2018; Decreto nº 2.007/2025','https://www.sooretama.es.gov.br/uploads/documento/20251223145711-decreto-n2007-2025.pdf'],
 ['jaguare-0916','09-16','São Cipriano','Jaguaré - ES','Lei municipal nº 589/2003; Decreto nº 2/2026','https://s3.amazonaws.com/el.com.br/portal/uploads/1915/documentos/1513/95d92f458d5df435e043ce0e2359e406.pdf'],
 ['jaguare-1022','10-22','São João Paulo II','Jaguaré - ES','Lei municipal nº 1452/2018; Decreto nº 2/2026','https://s3.amazonaws.com/el.com.br/portal/uploads/1915/documentos/1513/95d92f458d5df435e043ce0e2359e406.pdf'],
 ['jaguare-1213','12-13','Emancipação política de Jaguaré','Jaguaré - ES','Lei municipal nº 589/2003; Decreto nº 2/2026','https://s3.amazonaws.com/el.com.br/portal/uploads/1915/documentos/1513/95d92f458d5df435e043ce0e2359e406.pdf'],
 ['joaoneiva-0511','05-11','Emancipação política de João Neiva','João Neiva - ES','Lei municipal nº 6/1989; Decreto nº 10.309/2025','https://s3.amazonaws.com/el.com.br/portal/uploads/1918/arquivos/E99AD24DAE5EB6ED2AD164A4CE88320E.pdf'],
 ['joaoneiva-0604','06-04','Corpus Christi','João Neiva - ES','Lei municipal nº 6/1989; Decreto nº 10.309/2025','https://s3.amazonaws.com/el.com.br/portal/uploads/1918/arquivos/E99AD24DAE5EB6ED2AD164A4CE88320E.pdf'],
 ['baixoguandu-0410','04-10','Dia da cidade','Baixo Guandu - ES','Lei Orgânica Municipal; Decreto nº 8.407/2026','https://pmbg.es.gov.br/wp-content/uploads/2023/02/DECRETO-No-8.407-26.pdf'],
 ['baixoguandu-0629','06-29','São Pedro','Baixo Guandu - ES','Lei Orgânica Municipal; Decreto nº 8.407/2026','https://pmbg.es.gov.br/wp-content/uploads/2023/02/DECRETO-No-8.407-26.pdf'],
 ['baixoguandu-1031','10-31','Dia do Evangélico e da Reforma Cristã','Baixo Guandu - ES','Lei Orgânica Municipal; Decreto nº 8.407/2026','https://pmbg.es.gov.br/wp-content/uploads/2023/02/DECRETO-No-8.407-26.pdf'],
 ['colatina-0612','06-12','Sagrado Coração de Jesus','Colatina - ES','Calendário da Seção Judiciária do Espírito Santo, Portaria TRF2 nº 845/2025','https://consorciobdjur.stj.jus.br/vufind/Record/trf2_175732/Details'],
 ['colatina-0822','08-22','Emancipação política de Colatina','Colatina - ES','Calendário oficial da Prefeitura de Colatina','https://www.colatina.es.gov.br/detalhe-da-agenda/26/'],
 ['novavenecia-0126','01-26','Emancipação política de Nova Venécia','Nova Venécia - ES','Lei nº 3.110/2011; calendário do IFES Nova Venécia 2026','https://gedoc.ifes.edu.br/documento/11A28BA298BDF8FB2C97D9BDFD66E76D'],
 ['novavenecia-0425','04-25','São Marcos, padroeiro','Nova Venécia - ES','Lei nº 3.110/2011; calendário do IFES Nova Venécia 2026','https://gedoc.ifes.edu.br/documento/11A28BA298BDF8FB2C97D9BDFD66E76D'],
 ['novavenecia-1031','10-31','Dia do Evangélico Veneciano','Nova Venécia - ES','Lei nº 3.222/2013; calendário do IFES Nova Venécia 2026','https://gedoc.ifes.edu.br/documento/11A28BA298BDF8FB2C97D9BDFD66E76D'],
 ['santateresa-0604','06-04','Corpus Christi','Santa Teresa - ES','Lei municipal nº 1.552/2004','https://www3.al.es.gov.br/Arquivo/Documents/ES/129531-202112071152214050-assinado.pdf'],
 ['santateresa-0626','06-26','Dia da Colonização','Santa Teresa - ES','Lei municipal nº 1.552/2004','https://www3.al.es.gov.br/Arquivo/Documents/ES/129531-202112071152214050-assinado.pdf'],
 ['santateresa-1015','10-15','Santa Teresa','Santa Teresa - ES','Lei municipal nº 1.552/2004','https://www3.al.es.gov.br/Arquivo/Documents/ES/129531-202112071152214050-assinado.pdf'],
 ['santateresa-1031','10-31','Dia da Reforma para os Luteranos','Santa Teresa - ES','Lei municipal nº 1.552/2004','https://www3.al.es.gov.br/Arquivo/Documents/ES/129531-202112071152214050-assinado.pdf'],
 ['saomateus-0921','09-21','Dia da cidade de São Mateus','São Mateus - ES','Calendário da Seção Judiciária do Espírito Santo, Portaria TRF2 nº 845/2025','https://consorciobdjur.stj.jus.br/vufind/Record/trf2_175732/Details'],
 ['portoseguro-0422','04-22','Descobrimento do Brasil','Porto Seguro - BA','Decreto municipal nº 16.949/2026, que altera o calendário de 2026','https://www.acessoinformacao.com.br/ba/portoseguro/diario-oficial/'],
 ['portoseguro-0630','06-30','Elevação de Porto Seguro à categoria de cidade','Porto Seguro - BA','Decreto municipal nº 16.949/2026, calendário de 2026','https://www.acessoinformacao.com.br/ba/portoseguro/diario-oficial/'],
 ['portoseguro-0815','08-15','Nossa Senhora D’Ajuda','Porto Seguro - BA','Decreto municipal nº 16.949/2026, calendário de 2026','https://www.acessoinformacao.com.br/ba/portoseguro/diario-oficial/'],
 ['portoseguro-0908','09-08','Nossa Senhora da Pena','Porto Seguro - BA','Decreto municipal nº 16.949/2026, calendário de 2026','https://www.acessoinformacao.com.br/ba/portoseguro/diario-oficial/'],
 ['teixeira-0518','05-18','Emancipação política (transferida em 2026)','Teixeira de Freitas - BA','Decreto municipal nº 196/2026; comunicado do TJBA','https://www7.tjba.jus.br/secao/lerPublicacao.wsp?tmp.id=42621&tmp.mostrarDiv=sim&tmp.secao=9'],
 ['teixeira-0604','06-04','Corpus Christi','Teixeira de Freitas - BA','Lei municipal nº 587/2011; Portaria SJBA-DIREF nº 57/2026','https://portal.trf1.jus.br/dspace/bitstream/123/412169/1/SEI_24520302_Portaria_SJBA_Diref_57.pdf'],
 ['teixeira-0629','06-29','São Pedro','Teixeira de Freitas - BA','Lei municipal nº 4/1986; Portaria SJBA-DIREF nº 57/2026','https://portal.trf1.jus.br/dspace/bitstream/123/412169/1/SEI_24520302_Portaria_SJBA_Diref_57.pdf'],
];
export const municipalHolidays2026=rows2026.map(([id,day,title,location,law,url])=>({id:'municipal-2026-'+id,eventDate:'2026-'+day,title,category:'Feriado municipal',location,calendarOnly:true,body:`Feriado municipal em 2026. ${law}. Verifique alterações posteriores. Fonte: ${url}`,sourceUrl:url}));
export const stateHolidays2026=[
 {id:'es-2026-penha',eventDate:'2026-04-13',title:'Nossa Senhora da Penha',category:'Feriado estadual',location:'Espírito Santo - ES',scopeUF:'ES',calendarOnly:true,body:'Lei estadual nº 11.010/2019. Data em 2026 conforme Decreto de Sooretama nº 2.007/2025. Verifique alterações posteriores.',sourceUrl:'https://www.sooretama.es.gov.br/uploads/documento/20251223145711-decreto-n2007-2025.pdf'},
 {id:'ba-2026-independencia',eventDate:'2026-07-02',title:'Independência da Bahia',category:'Feriado estadual',location:'Bahia - BA',scopeUF:'BA',calendarOnly:true,body:'Feriado estadual de 2026 conforme calendário de Porto Seguro. Verifique alterações posteriores.',sourceUrl:'https://www.acessoinformacao.com.br/ba/portoseguro/diario-oficial/'}
];
const commemorations=[
 ['abelhas','05-20','Dia Mundial das Abelhas','https://www.gov.br/agricultura/pt-br/assuntos/noticias/2022/politicas-do-mapa-incentivam-a-producao-nacional-de-mel'],
 ['arvore','09-21','Dia da Árvore','https://bvsms.saude.gov.br/bvs/produtos/Alerta_0901.pdf'],
 ['ti','10-19','Dia do Profissional de TI','https://goias.gov.br/juceg/dia-do-profissional-de-ti-destaca-suporte-essencial-para-atividades-da-juceg/']
];
export function commemorativeDates(year){return commemorations.map(([id,day,title,url])=>({id:`comemorativa-${id}-${year}`,eventDate:`${year}-${day}`,title,category:'Data comemorativa',location:'',calendarOnly:true,body:`Data comemorativa. Fonte: ${url}`,sourceUrl:url}))}
