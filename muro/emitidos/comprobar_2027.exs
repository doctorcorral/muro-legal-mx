# Ejecuta el Elixir emitido por `muro emit muro/hechos_2027.muro --backend elixir` (Muro 0.27.8) y compara
# con lo que fijan las pruebas `refl` de hechos_2027.muro. Uso:
#   elixir -r <repo de muro>/lib/muro/word.ex -r muro/emitidos/hechos_2027.ex muro/emitidos/comprobar_2027.exs
alias Hechos2027, as: H
c = fn name, got, want -> IO.puts("#{if got == want, do: "OK ", else: "MAL"} #{name}: #{inspect(got)}") ; if got != want, do: System.halt(1) end
for {p, w} <- [fisica: :true, moral: :false, fisica_entre_topes: :true, fisica_tope: :true, fisica_sobre_tope: :false,
               fisica_inicia_tope: :true, fisica_inicia_sobre: :false, fisica_salario_tope: :true, fisica_salario_sobre: :false,
               fisica_socia: :false, fisica_reanuda_tope: :true, fisica_reanuda_sobre: :false,
               fisica_salio_incumplimiento_vuelve: :true, fisica_salio_mismo_ejercicio: :false,
               fisica_salio_sin_corriente: :false, fisica_salio_sobre: :false] do
  c.("puede_optar_113E_2027 #{p}", H.puede_optar_113E_2027(p), w)
end
c.("sale exceso", H.sale_de_resico_113E_p3(:fisica_exceso), :true)
c.("sale tope", H.sale_de_resico_113E_p3(:fisica_tope), :false)
c.("definitivos exceso", H.pagos_transcurridos_definitivos_113E_p3(:fisica_exceso), :true)
c.("definitivos 113G", H.pagos_transcurridos_definitivos_113E_p3(:fisica_incumple_113G), :false)
c.("consecuencia ambos", H.consecuencia_salida_113E_p3(H.causa_salida_113E_p3(:fisica_exceso_y_113G)), :mes_siguiente_y_pagos_definitivos)
for {p, e, x} <- [{:fisica_agro_exenta, :true, :false}, {:fisica_agro_sobre, :false, :true}, {:fisica_agro_entre, :true, :false}] do
  c.("exento_113E_p9 #{p}", H.exento_113E_p9(p), e); c.("paga_excedente_113E_p9 #{p}", H.paga_excedente_113E_p9(p), x)
end
c.("excedente LIF 2027", H.excedente_agropecuario_lif_2027(:fisica_agro_sobre), 1)
for {i, w} <- [{500000000, {:valor, 12500000}}, {500000001, :fuera}, {350000001, {:valor, 8750000}}, {2500000, {:valor, 25000}}] do
  c.("mensual 2027 #{i}", H.isr_mensual_sin_ajustar_2027(i), w)
end
for {i, w} <- [{30000000, {:valor, 300000}}, {30000001, {:valor, 330000}}, {100000000, {:valor, 1500000}},
               {250000000, {:valor, 5000000}}, {500000000, {:valor, 12500000}}, {500000001, :fuera}] do
  c.("anual 2027 #{i}", H.isr_anual_sin_ajustar_2027(i), w)
end
c.("rmf puede_optar fisica", H.puede_optar_113E_rmf_2027(:fisica), :true)
c.("rmf puede_optar socia", H.puede_optar_113E_rmf_2027(:fisica_socia), :false)
c.("base 3.13.11 cruza millon", H.base_mensual_agropecuaria_3_13_11(99000000, 2000000), {:valor, 1000000})
c.("releva agro exenta", H.releva_retencion_actividad_3_13_26(:fisica_agro_exenta), :true)
c.("no releva fisica", H.releva_retencion_actividad_3_13_26(:fisica), :false)
c.("periodicidad ley vs 3.13.35", H.misma_periodicidad(H.periodicidad_113E_p4(), H.periodicidad_opcion_3_13_35()), :false)
c.("trimestral 75000", H.isr_trimestral_3_13_35(7500000), {:valor, 75000})
c.("trimestral tope", H.isr_trimestral_3_13_35(500000000), {:valor, 12500000})
c.("trimestral sobre tope", H.isr_trimestral_3_13_35(500000001), :fuera)
c.("tramo trimestral 5M", H.ultimo_tramo_trimestral_3_13_35_centavos(), 500000000)
c.("113I con 3 omisiones", H.omisiones_activan_113I(3), :true)
c.("113I con 2 omisiones", H.omisiones_activan_113I(2), :false)
c.("tension 113I con 3", H.tension_permanencia_con_113I(3), :true)
c.("sin tension 113I con 2", H.tension_permanencia_con_113I(2), :false)
c.("sale por 113G", H.sale_de_resico_113E_p3(:fisica_incumple_113G), :true)
c.("tension vs CFF 66A", H.tension_3_13_37_vs_cff_66A(), :true)
c.("tasa 1.42 coincide LIF", H.tasa_3_13_37_coincide_lif_art11(), :true)
IO.puts("todo bien")
