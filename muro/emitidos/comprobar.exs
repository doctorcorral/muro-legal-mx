# Ejecuta el Elixir emitido por `muro emit muro/hechos.muro --backend elixir` (Muro 0.27.8) y compara
# con lo que fijan las pruebas `refl` de hechos.muro. Uso:
#   elixir -r <repo de muro>/lib/muro/word.ex -r muro/emitidos/hechos.ex muro/emitidos/comprobar.exs
alias Hechos, as: H
c = fn name, got, want -> IO.puts("#{if got == want, do: "OK ", else: "MAL"} #{name}: #{inspect(got)}") ; if got != want, do: System.halt(1) end
for {p, w} <- [fisica: :true, moral: :false, fisica_tope: :true, fisica_sobre_tope: :false, fisica_socia: :false,
               fisica_salario_tope: :true, fisica_salario_sobre: :false, fisica_inactiva_rfc: :false, fisica_reanuda_tope: :true,
               fisica_reanuda_sobre: :false, fisica_sin_32D: :false, fisica_69B: :false, fisica_salio_incumplimiento: :false,
               fisica_salio_exceso_vuelve: :true, fisica_salio_exceso_sin_corriente: :false, fisica_salio_exceso_sobre: :false,
               fisica_salio_ambos: :false, fisica_estimulo: :true, fisica_agro_exenta: :true, fisica_socia_3139: :false,
               fisica_parcial_3133: :true, fisica_inicia_tope: :true, fisica_inicia_sobre: :false, fisica_parte_relacionada: :false,
               fisica_extranjera_ep: :false, fisica_rfp: :false, fisica_art94: :false] do
  c.("puede_optar_113E #{p}", H.puede_optar_113E(p), w)
end
for {p, w} <- [fisica: :true, fisica_socia_3139: :true, fisica_socia_3139_sin_aclaracion: :false, fisica_parte_relacionada_3139: :false,
               fisica_socia: :false, fisica_parcial_3133: :false, fisica_69B: :false] do
  c.("puede_optar_113E_rmf_2026 #{p}", H.puede_optar_113E_rmf_2026(p), w)
end
c.("cumple_113I_p3 fisica_estimulo", H.cumple_113I_p3(:fisica_estimulo), :false)
for {p, e, x} <- [{:fisica_agro_exenta, :true, :false}, {:fisica_agro_sobre, :false, :true}, {:fisica_agro_99, :false, :false}] do
  c.("exento_113E_p9 #{p}", H.exento_113E_p9(p), e); c.("paga_excedente_113E_p9 #{p}", H.paga_excedente_113E_p9(p), x)
end
for {pr, m, b, i} <- [{0, 90000000, 0, 0}, {0, 90000001, 1, 0}, {89000000, 2000000, 1000000, 10000}, {90000000, 3000000, 3000000, 33000}] do
  c.("base_3_13_11 #{pr} #{m}", H.base_mensual_agropecuaria_3_13_11(pr, m), {:valor, b})
  c.("isr_3_13_11 #{pr} #{m}", H.isr_mensual_agropecuario_3_13_11(pr, m, 0), {:valor, i})
end
c.("isr retenido 250 sobre cruce", H.isr_mensual_agropecuario_3_13_11(89000000, 2000000, 25000), {:valor, 0})
c.("saldo retenido 250 sobre cruce", H.saldo_a_favor_agropecuario_3_13_11(89000000, 2000000, 25000), {:valor, 15000})
c.("base tramo cruzado", H.base_mensual_agropecuaria_3_13_11(89000000, 3500000), {:valor, 2500000})
c.("isr tramo por la base", H.isr_mensual_agropecuario_3_13_11(89000000, 3500000, 0), {:valor, 25000})
c.("base ya excedido estricto", H.base_mensual_agropecuaria_3_13_11(90000001, 3000000), {:valor, 3000000})
c.("impuesto exento bajo", H.impuesto_mensual_debido(:fisica_agro_bajo, 10000000, 0), {:valor, 0})
c.("impuesto no exento", H.impuesto_mensual_debido(:fisica, 10000000, 0), {:valor, 200000})
c.("exclusivo cero", H.se_dedica_exclusivamente_113E_p10(:fisica_agro_cero), :true)
c.("3.13.24 ley no", H.se_dedica_exclusivamente_113E_p10(:fisica_agro_activo), :false)
c.("3.13.24 regla si", H.se_dedica_exclusivamente_3_13_24(:fisica_agro_activo), :true)
c.("3.13.24 no", H.se_dedica_exclusivamente_3_13_24(:fisica_agro_activo_no), :false)
c.("3.13.24 p9 no cubre activo", H.enajenacion_activos_cubierta_por_p9_3_13_24(), :false)
c.("3.13.25 si", H.puede_aplicar_p9_p10_3_13_25(:fisica_agro_pension), :true)
c.("3.13.25 no", H.puede_aplicar_p9_p10_3_13_25(:fisica_agro_pension_no), :false)
c.("3.13.26 bajo", H.releva_retencion_actividad_3_13_26(:fisica_agro_bajo), :true)
c.("3.13.26 excedido", H.releva_retencion_actividad_3_13_26(:fisica_agro_sobre), :false)
c.("3.13.26 sin leyenda", H.releva_retencion_actividad_3_13_26(:fisica_agro_exenta), :false)
c.("3.13.26 activo actividad", H.releva_retencion_actividad_3_13_26(:fisica_agro_activo), :true)
c.("retencion actividad exenta", H.retencion_esperada_3_13_26(:fisica_agro_bajo, 2000000, 0), {:valor, 0})
c.("retencion venta no relevada", H.retencion_esperada_3_13_26(:fisica_agro_activo, 0, 2000000), {:valor, 25000})
c.("retencion esperada excedido", H.retencion_esperada_3_13_26(:fisica_agro_sobre, 2000000, 0), {:valor, 25000})
c.("cero agro de activo", H.impuesto_mensual_rmf_2026(:fisica_agro_activo, 10000000, 0, 0), {:valor, 0})
c.("tabla de la venta", H.impuesto_mensual_rmf_2026(:fisica_agro_activo, 10000000, 10000000, 0), {:valor, 200000})
c.("ley no exenta al activo", H.impuesto_mensual_debido(:fisica_agro_activo, 10000000, 0), {:valor, 200000})
c.("cero con pension", H.impuesto_mensual_rmf_2026(:fisica_agro_pension, 8000000, 0, 0), {:valor, 0})
c.("pension cargada como venta", H.impuesto_mensual_rmf_2026(:fisica_agro_pension, 8000000, 1000000, 0), {:valor, 10000})
c.("partes 80 mil y 20 mil", H.impuesto_mensual_rmf_2026(:fisica_agro_activo, 10000000, 2000000, 0), {:valor, 20000})
c.("momento con causas concurrentes", H.momento_de_salida_113E_p3(H.causa_salida_113E_p3(:fisica_exceso_y_113G)), :desde_mes_siguiente_al_exceso)
c.("causas exceso y 113G", H.causa_salida_113E_p3(:fisica_exceso_y_113G), {:causas, :true, :true, :false})
c.("p7 veta si hay incumplimiento", H.reingreso_vedado_por_estas_causas(:fisica_exceso_y_113G), :true)
for {p, b, w} <- [{:mes_2026_01, :true, 17}, {:mes_2026_04, :true, 18}, {:mes_2026_09, :false, 19}, {:mes_2026_03, :true, 20}, {:mes_2026_03, :false, 17},
                {:mes_prorroga_viernes, :true, 21}, {:mes_prorroga_viernes, :false, 18},
                {:mes_festivo_p1, :true, 18}, {:mes_sin_dia_habil, :true, 37}] do
  c.("ultimo_dia #{p} banco=#{b}", H.ultimo_dia_del_plazo_113E_p4(p, b), w)
end
for {n, w} <- [mes_neto_18: :false, mes_abril_18: :true, mes_abril_19: :false, mes_sept_19: :true, mes_sept_20: :false,
               mes_marzo_20_banco: :true, mes_marzo_18_sin_banco: :false, mes_marzo_21_banco: :false] do
  c.("cumple_plazo_113E_p4 #{n}", H.cumple_plazo_113E_p4(apply(H, n, [])), w)
end
for {i, w} <- [{2500000, {:valor, 25000}}, {8333333, {:valor, 125000}}, {20833334, {:valor, 520800}}, {350000000, {:valor, 8750000}}, {350000001, :fuera}] do
  c.("isr_mensual_a_pagar #{i}", H.isr_mensual_a_pagar(i), w)
end
c.("neto 83,333.33 - 999.48", H.isr_mensual_a_pagar_neto(8333333, 99948), {:valor, 25100})
IO.puts("todo bien")
