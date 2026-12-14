// Homepage "Now Listening" strip: the newest weekly chart's top five covers,
// each linking to that chart. latest_chart comes from js/charts.js, which
// new_chart.py rewrites every week, so this never needs editing by hand.
(function () {
    if (typeof latest_chart === "undefined") return;

    var box = document.getElementById("now_listening_covers");
    var chart_link = document.getElementById("now_listening_chart");

    chart_link.href = latest_chart.link;
    chart_link.textContent = latest_chart.title;

    var images = latest_chart.covers || [];
    if (images.length === 0) {
        // The covers couldn't be sliced for this chart: show the whole chart image
        box.classList.add("whole-chart");
        images = [latest_chart.image];
    }

    images.forEach(function (src, i) {
        var link = document.createElement("a");
        link.href = latest_chart.link;

        var img = document.createElement("img");
        img.src = src;
        img.alt = latest_chart.covers && latest_chart.covers.length
            ? "#" + (i + 1) + " in " + latest_chart.title
            : "Album chart: " + latest_chart.title;

        link.append(img);
        box.append(link);
    });
})();
