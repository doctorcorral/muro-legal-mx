# Ejecuta el Elixir emitido por `muro emit muro/vigencias.muro --backend elixir` (Muro 0.27.8) y compara
# con las pruebas `refl` de vigencias.muro. Uso:
#   elixir -r <repo de muro>/lib/muro/word.ex -r muro/emitidos/vigencias.ex muro/emitidos/comprobar_vigencias.exs
alias Vigencias, as: V
c = fn name, got, want -> IO.puts("#{if got == want, do: "OK ", else: "MAL"} #{name}: #{inspect(got)}") ; if got != want, do: System.halt(1) end
for {n, p, w} <- [{:rmf_2026, :ejercicio_2026, :true}, {:rmf_2026, :ejercicio_2027, :false}, {:rmf_2027, :ejercicio_2027, :false},
                  {:rmf_2026_quinta_anticipada, :ejercicio_2026, :false}, {:lisr_seccion_IV_2022, :ejercicio_2026, :true},
                  {:lisr_seccion_IV_2027, :ejercicio_2026, :false}, {:lisr_seccion_IV_2027, :ejercicio_2027, :true},
                  {:lif_2027, :ejercicio_2027, :true}] do
  c.("rige_en #{n} #{p}", V.rige_en(n, p), w)
end
c.("coexisten rmf_2026 lisr_2027", V.coexisten(:rmf_2026, :lisr_seccion_IV_2027), :false)
c.("coexisten rmf_2026 lisr_2022", V.coexisten(:rmf_2026, :lisr_seccion_IV_2022), :true)
for {h, v26, arr, cl} <- [{:h1_topes, :consistente, :true, :solo_arrastre},
                         {:h2_regla_3_13_5_fr_II, :consistente, :true, :solo_arrastre},
                         {:h3_regla_3_13_29, :inconsistente, :true, :contradiccion_vigente},
                         {:h4_regla_3_13_7, :inconsistente, :true, :contradiccion_vigente},
                         {:h5_regla_3_13_11_base, :consistente, :false, :sin_conflicto},
                         {:h6_transitorio_15, :inconsistente, :true, :contradiccion_vigente},
                         {:h7_regla_3_13_34, :consistente, :false, :sin_conflicto},
                         {:h8_errata_transitorio_17, :consistente, :false, :errata}] do
  c.("veredicto #{h} 2026", V.veredicto(h, :ejercicio_2026), v26)
  c.("veredicto #{h} 2027", V.veredicto(h, :ejercicio_2027), :indeterminado)
  c.("arrastre #{h}", V.riesgo_de_arrastre(h), arr)
  c.("clase #{h}", V.clase(h), cl)
end
IO.puts("todo bien")
