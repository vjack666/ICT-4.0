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
      const events = [...svg.querySelectorAll("[data-bos-break]")];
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
      for (const node of events) {
        const {bosPivot, bosBreak, level, direction} = node.dataset;
        const segment = chart.addSeries(L.LineSeries, {
          color: "#ffcf73", lineStyle: L.LineStyle.Dashed, lineWidth: 2,
          priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false,
        });
        segment.setData([{time: Number(bosPivot), value: Number(level)}, {time: Number(bosBreak), value: Number(level)}]);
        marks.push(
          {time: Number(bosPivot), position: direction === "UP" ? "aboveBar" : "belowBar", shape: "circle", color: "#ffcf73"},
          {time: Number(bosBreak), position: "inBar", shape: "circle", color: "#ffcf73", text: "BOS"},
        );
      }
      if (marks.length) L.createSeriesMarkers(prices, marks.sort((a, b) => a.time - b.time));
      chart.timeScale().fitContent();
      if (!panel.querySelector("canvas")) throw new Error("No canvas");
      svg.style.display = "none";
      panel.dataset.ictRows = String(prices.data().length);
      panel.dataset.ictBos = String(events.length);
    } catch (_) {
      panel.remove();
      svg.style.display = "";
      section.dataset.ictFallback = "static";
    }
  }
})();
