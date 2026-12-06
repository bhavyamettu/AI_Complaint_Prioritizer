/**
 * AI Complaint Prioritizer - Interactive Map Location Picker (Leaflet)
 */

let pickerMap = null;
let pickerMarker = null;

function initMapPicker() {
  const container = document.getElementById('map-picker-container');
  if (!container || typeof L === 'undefined') return;

  if (container._leaflet_id) {
    container._leaflet_id = null;
  }

  const defaultLat = 19.0760;
  const defaultLng = 72.8777;

  pickerMap = L.map('map-picker-container').setView([defaultLat, defaultLng], 13);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(pickerMap);

  pickerMarker = L.marker([defaultLat, defaultLng], { draggable: true }).addTo(pickerMap);

  pickerMarker.on('dragend', function (e) {
    const coord = pickerMarker.getLatLng();
    updateCoordinates(coord.lat, coord.lng);
  });

  pickerMap.on('click', function (e) {
    pickerMarker.setLatLng(e.latlng);
    updateCoordinates(e.latlng.lat, e.latlng.lng);
  });

  // Current GPS Location Button
  const gpsBtn = document.getElementById('btn-get-gps');
  if (gpsBtn) {
    gpsBtn.addEventListener('click', (e) => {
      e.preventDefault();
      if (navigator.geolocation) {
        gpsBtn.textContent = 'Detecting GPS...';
        navigator.geolocation.getCurrentPosition(
          (pos) => {
            const lat = pos.coords.latitude;
            const lng = pos.coords.longitude;
            pickerMap.setView([lat, lng], 15);
            pickerMarker.setLatLng([lat, lng]);
            updateCoordinates(lat, lng);
            gpsBtn.textContent = '📍 GPS Located';
            showToast('GPS Location updated successfully!', 'success');
          },
          (err) => {
            gpsBtn.textContent = '📍 Detect Current GPS';
            showToast('Could not fetch GPS location. Please select on map.', 'warning');
          }
        );
      }
    });
  }
}

function updateCoordinates(lat, lng) {
  const latInput = document.getElementById('latitude_input');
  const lngInput = document.getElementById('longitude_input');
  const addressInput = document.getElementById('address_input');

  if (latInput) latInput.value = lat.toFixed(6);
  if (lngInput) lngInput.value = lng.toFixed(6);

  if (addressInput && (!addressInput.value || addressInput.value.includes('Lat:'))) {
    addressInput.value = `Selected Location (Lat: ${lat.toFixed(4)}, Lng: ${lng.toFixed(4)})`;
  }
}

document.addEventListener('DOMContentLoaded', () => {
  initMapPicker();
});
