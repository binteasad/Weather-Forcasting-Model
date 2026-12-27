                chart.add_trace(go.Bar(
                x=["Temperature", "Rainfall", "Wind Speed", "Humidity"],
                y=[
                    predictions["Temperature"],
                    max(0, predictions["Rainfall"]),
                    max(0, predictions["Wind Speed"]),
                    np.clip(predictions["Humidity"], 0, 100)
                ],
                text=[
                    f"{predictions['Temperature']:.1f} °C",
                    f"{max(0, predictions['Rainfall']):.1f} mm",
                    f"{max(0, predictions['Wind Speed']):.1f} km/h",
                    f"{np.clip(predictions['Humidity'], 0, 100):.1f}%"
                ],
                textposition="auto"
            ))

            chart.update_layout(
                template="plotly_dark",
                paper_bgcolor="#102b4e",
                plot_bgcolor="#102b4e",
                font=dict(color="white", size=14),
                title=dict(
                    text="Predicted Weather Parameters",
                    font=dict(color="white", size=22)
                ),
                xaxis=dict(
                    title="Weather Parameters",
                    color="white",
                    tickfont=dict(color="white", size=13),
                    gridcolor="#45617d",
                    linecolor="white"
                ),
                yaxis=dict(
                    title="Predicted Values",
                    color="white",
                    tickfont=dict(color="white", size=13),
                    gridcolor="#45617d",
                    linecolor="white"
                ),
                height=420
            )

            st.plotly_chart(chart, use_container_width=True)
