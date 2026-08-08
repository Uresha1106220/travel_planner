document.addEventListener("DOMContentLoaded", () => {
    // ----------------------------------------------------
    // Days Slider Value Label Sync
    // ----------------------------------------------------
    const daysSlider = document.getElementById("days");
    const daysValLabel = document.getElementById("days-val");
    
    daysSlider.addEventListener("input", () => {
        daysValLabel.textContent = `${daysSlider.value} day${daysSlider.value == 1 ? '' : 's'}`;
    });

    // ----------------------------------------------------
    // Leaflet Map Initialization
    // ----------------------------------------------------
    // Using CartoDB Dark Matter tiles for a premium matching aesthetic
    const map = L.map('map').setView([20.0, 0.0], 2);
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    let markers = [];
    let routePolyline = null;

    function clearMap() {
        // Remove markers
        markers.forEach(marker => map.removeLayer(marker));
        markers = [];
        // Remove lines
        if (routePolyline) {
            map.removeLayer(routePolyline);
            routePolyline = null;
        }
    }

    function plotItineraryOnMap(itineraryData) {
        clearMap();
        
        const coordinates = [];
        let markerColors = ["#f97316", "#0ea5e9", "#10b981", "#8b5cf6", "#f43f5e"];

        // Collect all coordinates in order of days and activities
        itineraryData.itinerary.forEach((day, dIdx) => {
            const color = markerColors[dIdx % markerColors.length];
            
            day.activities.forEach((act) => {
                if (act.lat && act.lng) {
                    coordinates.push([act.lat, act.lng]);

                    // Custom colored circle marker
                    const marker = L.circleMarker([act.lat, act.lng], {
                        radius: 8,
                        fillColor: color,
                        color: "#fff",
                        weight: 2,
                        opacity: 1,
                        fillOpacity: 0.9
                    }).addTo(map);

                    // Custom popup
                    marker.bindPopup(`
                        <div style="color:#090d16; font-family:'Outfit', sans-serif;">
                            <strong style="color:${color}; text-transform:uppercase; font-size:0.75rem;">Day ${day.day} - ${act.time}</strong>
                            <h4 style="margin: 0.2rem 0; font-size:0.9rem;">${act.title}</h4>
                            <p style="margin:0; font-size:0.8rem; color:#4b5563;">Cost: $${act.cost}</p>
                        </div>
                    `);

                    // Save reference with id/name to zoom in from list
                    marker.customData = { title: act.title, lat: act.lat, lng: act.lng };
                    markers.push(marker);
                }
            });
        });

        // Draw connecting route polyline
        if (coordinates.length > 1) {
            routePolyline = L.polyline(coordinates, {
                color: 'rgba(249, 115, 22, 0.45)',
                weight: 3,
                dashArray: '5, 8'
            }).addTo(map);
        }

        // Fit map boundaries to fit all markers
        if (coordinates.length > 0) {
            const bounds = L.latLngBounds(coordinates);
            map.fitBounds(bounds, { padding: [50, 50] });
        }
    }

    function locateActivityOnMap(title) {
        const marker = markers.find(m => m.customData.title === title);
        if (marker) {
            map.setView([marker.customData.lat, marker.customData.lng], 15);
            marker.openPopup();
        }
    }

    // ----------------------------------------------------
    // Chart.js Budget Chart Setup
    // ----------------------------------------------------
    let budgetChart = null;

    function renderBudgetChart(breakdown, budgetLimit) {
        const canvas = document.getElementById("budgetPieChart");
        const emptyState = document.getElementById("budget-fallback-empty");

        canvas.style.display = "block";
        emptyState.style.display = "none";

        const ctx = canvas.getContext("2d");

        if (budgetChart) {
            budgetChart.destroy();
        }

        budgetChart = new Chart(ctx, {
            type: "doughnut",
            data: {
                labels: ["Lodging", "Dining", "Sightseeing", "Transport"],
                datasets: [{
                    data: [breakdown.lodging, breakdown.dining, breakdown.activities, breakdown.transportation],
                    backgroundColor: ["#3b82f6", "#10b981", "#f97316", "#8b5cf6"],
                    borderWidth: 1,
                    borderColor: "#111827"
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            color: '#9ca3af',
                            font: { family: 'Outfit', size: 11 }
                        }
                    },
                    tooltip: {
                        backgroundColor: '#1f2937',
                        titleFont: { family: 'Outfit', weight: 'bold' },
                        bodyFont: { family: 'Outfit' },
                        callbacks: {
                            label: function(context) {
                                return ` ${context.label}: $${context.raw.toFixed(2)}`;
                            }
                        }
                    }
                },
                cutout: "70%"
            }
        });
    }

    // ----------------------------------------------------
    // Dynamic Render Itinerary & Days tabs
    // ----------------------------------------------------
    const dayTabs = document.getElementById("day-tabs");
    const timelineActivities = document.getElementById("timeline-activities");
    const advisoryText = document.getElementById("advisory-text");
    
    const timelineEmpty = document.getElementById("timeline-empty");
    const timelineLoading = document.getElementById("timeline-loading");

    let currentItineraryData = null;

    function selectDay(dayNum) {
        // Toggle Active tab class
        const tabs = dayTabs.querySelectorAll(".day-tab");
        tabs.forEach(t => t.classList.remove("active"));
        dayTabs.querySelector(`[data-day="${dayNum}"]`).classList.add("active");

        // Clear and render activities for selected day
        timelineActivities.innerHTML = "";
        const dayPlan = currentItineraryData.itinerary.find(d => d.day === dayNum);
        
        if (dayPlan) {
            dayPlan.activities.forEach(act => {
                const card = document.createElement("div");
                card.className = "activity-card";
                card.innerHTML = `
                    <div class="activity-node"></div>
                    <div class="activity-time">${act.time}</div>
                    <div class="activity-body">
                        <div class="activity-title-row">
                            <h4 class="activity-title">${act.title}</h4>
                            <span class="activity-cost">$${act.cost}</span>
                        </div>
                        <p class="activity-desc">${act.desc}</p>
                        ${act.lat ? `<button type="button" class="map-locate-btn" data-title="${act.title}"><i class="fa-solid fa-location-crosshairs"></i> Show on Map</button>` : ''}
                    </div>
                `;
                timelineActivities.appendChild(card);
            });

            // Bind map focus buttons
            const focusBtns = timelineActivities.querySelectorAll(".map-locate-btn");
            focusBtns.forEach(btn => {
                btn.addEventListener("click", () => {
                    locateActivityOnMap(btn.getAttribute("data-title"));
                });
            });
        }
    }

    function renderDayTabs(daysCount) {
        dayTabs.innerHTML = "";
        for (let i = 1; i <= daysCount; i++) {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "day-tab";
            btn.setAttribute("data-day", i);
            btn.textContent = `Day ${i}`;
            btn.addEventListener("click", () => selectDay(i));
            dayTabs.appendChild(btn);
        }
    }

    function renderAdvisory(data) {
        advisoryText.innerHTML = `
            <div class="adv-section">
                <div class="adv-title"><i class="fa-solid fa-umbrella"></i> Weather Forecast</div>
                <div class="adv-text">${data.weather}</div>
            </div>
            <div class="adv-section" style="margin-top:0.8rem;">
                <div class="adv-title"><i class="fa-solid fa-circle-exclamation"></i> Travel Smart Tips</div>
                <div class="adv-text">${data.advisory}</div>
            </div>
            <div class="adv-section" style="margin-top:0.8rem; border-top:1px solid var(--bg-border); padding-top:0.8rem;">
                <div class="adv-title"><i class="fa-solid fa-wallet"></i> Budget Valuation</div>
                <div class="adv-text">Estimated Total: <strong style="color:var(--accent-green)">$${data.budget_breakdown.total_estimated}</strong> of your $${data.budget_limit} budget.</div>
            </div>
        `;
    }

    // ----------------------------------------------------
    // Form Submit Submission
    // ----------------------------------------------------
    const planningForm = document.getElementById("planning-form");

    planningForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        // UI status changes
        timelineEmpty.style.display = "none";
        timelineLoading.style.display = "flex";
        timelineActivities.style.display = "none";

        const destination = document.getElementById("destination").value;
        const days = parseInt(daysSlider.value);
        const style = document.getElementById("style").value;
        const budget = parseFloat(document.getElementById("budget").value);

        try {
            const response = await fetch("/api/plan", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ destination, days, style, budget })
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || "Failed to create travel plan.");
            }

            const data = await response.json();
            
            // Set global active itinerary data
            currentItineraryData = data;
            
            // Trigger maps plotting
            plotItineraryOnMap(data);

            // Render components
            renderDayTabs(data.days);
            renderAdvisory(data);
            renderBudgetChart(data.budget_breakdown, data.budget_limit);

            // Set active states
            timelineLoading.style.display = "none";
            timelineActivities.style.display = "block";
            selectDay(1); // Set Day 1 as active by default

        } catch (error) {
            alert(error.message);
            timelineLoading.style.display = "none";
            timelineEmpty.style.display = "flex";
        }
    });
});
