# Ejecuta el Elixir emitido por `muro emit muro/vigencias.muro --backend elixir` (Muro 0.28.7) y compara
# con las pruebas `refl` de vigencias.muro. Uso:
#   elixir -r <repo de muro>/lib/muro/word.ex -r muro/emitidos/vigencias.ex muro/emitidos/comprobar_vigencias.exs
alias Vigencias, as: V
c = fn name, got, want -> IO.puts("#{if got == want, do: "OK ", else: "MAL"} #{name}: #{inspect(got)}") ; if got != want, do: System.halt(1) end
for {n, p, w} <- [{:rmf_2026, :ejercicio_2026, :true}, {:rmf_2026, :ejercicio_2027, :false},
                  {:rmf_2027, :ejercicio_2027, :true}, {:rmf_2027, :ejercicio_2026, :false},
                  {:rmf_2026_quinta, :ejercicio_2026, :false}, {:lisr_seccion_IV_2022, :ejercicio_2026, :true},
                  {:lisr_seccion_IV_2027, :ejercicio_2026, :false}, {:lisr_seccion_IV_2027, :ejercicio_2027, :true},
                  {:lif_2027, :ejercicio_2027, :true}] do
  c.("rige_en #{n} #{p}", V.rige_en(n, p), w)
end
c.("coexisten rmf_2026 lisr_2027", V.coexisten(:rmf_2026, :lisr_seccion_IV_2027), :false)
c.("coexisten rmf_2026 lisr_2022", V.coexisten(:rmf_2026, :lisr_seccion_IV_2022), :true)
c.("coexisten rmf_2027 lisr_2027", V.coexisten(:rmf_2027, :lisr_seccion_IV_2027), :true)
for {h, v26, v27, arr, cl} <- [{:h1_topes, :consistente, :consistente, :true, :solo_arrastre},
                         {:h2_regla_3_13_5_fr_II, :consistente, :consistente, :true, :solo_arrastre},
                         {:h3_regla_3_13_29, :inconsistente, :inconsistente, :true, :contradiccion_vigente},
                         {:h4_regla_3_13_7, :inconsistente, :inconsistente, :true, :contradiccion_vigente},
                         {:h5_regla_3_13_11_base, :consistente, :consistente, :false, :sin_conflicto},
                         {:h6_transitorio_15, :inconsistente, :inconsistente, :true, :contradiccion_vigente},
                         {:h7_regla_3_13_34, :consistente, :consistente, :false, :sin_conflicto},
                         {:h8_errata_transitorio_17, :consistente, :consistente, :false, :errata},
                         {:h9_regla_3_13_35, :indeterminado, :inconsistente, :false, :contradiccion_vigente},
                         {:h10_regla_3_13_37, :indeterminado, :inconsistente, :false, :contradiccion_vigente},
                         {:h11_regla_3_13_37_cff, :indeterminado, :inconsistente, :false, :contradiccion_vigente}] do
  c.("veredicto #{h} 2026", V.veredicto(h, :ejercicio_2026), v26)
  c.("veredicto #{h} 2027", V.veredicto(h, :ejercicio_2027), v27)
  c.("arrastre #{h}", V.riesgo_de_arrastre(h), arr)
  c.("clase #{h}", V.clase(h), cl)
end
c.("rige_en cff 2026", V.rige_en(:cff, :ejercicio_2026), :true)
c.("rige_en cff 2027", V.rige_en(:cff, :ejercicio_2027), :true)
# Regresión B2: 2026 consistente + 2027 inconsistente + arrastre → contradicción vigente (no solo-arrastre).
c.("clase_de regresion 2027 inconsistente", V.clase_de(:consistente, :inconsistente, :true, :false), :contradiccion_vigente)
IO.puts("todo bien")
