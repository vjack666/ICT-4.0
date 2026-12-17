(() => {
  const L = window.LightweightCharts;
  const brokerLabel = t => new Date(t * 1000).toISOString().slice(0, 16).replace("T", " ");
  for (const section of document.querySelectorAll("section[data-frame]")) {
    const svg = section.querySelector("svg");
    const panel = document.createElement("div");
    panel.style.height = "290px";
    try {
      const rows = [...svg.querySelectorAll("[data-ohlc]")].map(node => {
        const [open, high, low, close] = JSON.parse(node.dataset.ohlc);
        return {time: Number(node.dataset.openBroker), open, high, low, close};
      });
      let marks = [];
      const events = [...svg.querySelectorAll("[data-structure]")];
      svg.before(panel);
      const chart = L.createChart(panel, {
        autoSize: true,
        layout: {background: {color: "#121925"}, textColor: "#e7eef7", attributionLogo: true},
        grid: {vertLines: {color: "#273549"}, horzLines: {color: "#273549"}},
        localization: {timeFormatter: brokerLabel},
        timeScale: {timeVisible: true, secondsVisible: false},
      });
      const prices = chart.addSeries(L.CandlestickSeries, {
        priceFormat: {type: "price", precision: 8, minMove: 0.00000001},
        priceLineVisible: false, lastValueVisible: false,
      });
      prices.setData(rows);
      if (section.dataset.lastChochLevel) {
        prices.createPriceLine({price: Number(section.dataset.lastChochLevel), color: "#b8a0ff",
          lineWidth: 1, lineStyle: L.LineStyle.Dashed, axisLabelVisible: true, title: "Último CHoCH"});
      }
      for (const node of events) {
        const {pivot, break: broken, level, direction, structure} = node.dataset;
        const color = structure === "CHoCH" ? "#b8a0ff" : "#ffcf73";
        const segment = chart.addSeries(L.LineSeries, {
          color, lineStyle: L.LineStyle.Dashed, lineWidth: 2,
          priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false,
        });
        segment.setData([{time: Number(pivot), value: Number(level)}, {time: Number(broken), value: Number(level)}]);
        marks.push(
          {time: Number(pivot), position: direction === "UP" ? "aboveBar" : "belowBar", shape: "circle", color},
          {time: Number(broken), position: "inBar", shape: "circle", color, text: structure},
        );
      }
      if (marks.length) L.createSeriesMarkers(prices, marks.sort((a, b) => a.time - b.time));
      chart.timeScale().fitContent();
      if (!panel.querySelector("canvas")) throw new Error("No canvas");
      svg.style.display = "none";
      panel.dataset.ictRows = String(prices.data().length);
      panel.dataset.ictBos = String(events.filter(node => node.dataset.structure === "BOS").length);
      panel.dataset.ictChoch = String(events.filter(node => node.dataset.structure === "CHoCH").length);
    } catch (_) {
      panel.remove();
      svg.style.display = "";
      section.dataset.ictFallback = "static";
    }
  }
})();
