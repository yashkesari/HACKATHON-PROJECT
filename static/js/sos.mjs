(() => {
  const demoMode = document.body.dataset.demoMode === 'true';
  const status = document.getElementById('status');
  const maps = document.getElementById('maps');
  const mode = document.getElementById('mode');
  const sos = document.getElementById('sos');
  const locate = document.getElementById('locate');
  let lastPosition = null;
  mode.textContent = demoMode
    ? 'DEMO MODE: pressing SOS will not place a real call.'
    : 'LIVE MODE: pressing SOS opens your phone dialler; you must confirm the call.';

  function showError(message) { status.textContent = message; }

  function captureLocation() {
    return new Promise((resolve, reject) => {
      if (!('geolocation' in navigator)) return reject(new Error('Geolocation is not supported by this browser.'));
      navigator.geolocation.getCurrentPosition(resolve,
        err => reject(new Error(err.code === 1 ? 'Location permission denied. You can still call emergency services.' :
          err.code === 2 ? 'Location unavailable. Check GPS and network, or call emergency services.' :
          'Location request timed out. You can retry or call emergency services.')),
        {enableHighAccuracy:true, timeout:12000, maximumAge:0});
    });
  }

  async function submitPosition(position) {
    const coords = position.coords;
    const response = await fetch('/api/emergency/location', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({latitude:coords.latitude, longitude:coords.longitude, accuracy_m:coords.accuracy})
    });
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'Could not process location.');
    lastPosition = data;
    status.textContent = `Location captured.\nLatitude: ${data.latitude}\nLongitude: ${data.longitude}\nAccuracy: ${Math.round(data.accuracy_m || coords.accuracy)} metres\nNo ambulance or hospital has been contacted.`;
    const link = document.createElement('a');
    link.href = data.maps_url; link.target = '_blank'; link.rel = 'noopener noreferrer';
    link.textContent = 'Find nearby hospitals on Google Maps';
    maps.replaceChildren(link);
    return data;
  }

  locate.addEventListener('click', async () => {
    locate.disabled = true; showError('Requesting GPS permission…'); maps.replaceChildren();
    try { await submitPosition(await captureLocation()); }
    catch (err) { showError(err.message); }
    finally { locate.disabled = false; }
  });

  sos.addEventListener('click', async () => {
    if (demoMode) {
      showError('DEMO: no phone call was placed. In a real emergency in India, call 112 from your phone.');
      try { await submitPosition(await captureLocation()); } catch (err) { showError(`${status.textContent}\n${err.message}`); }
      return;
    }
    if (!window.confirm('Open your phone dialler to call India emergency number 112? You must press Call yourself.')) return;
    // Start dialler directly from the user's click. This does not guarantee connection.
    window.location.href = 'tel:112';
    // GPS is optional and must never delay the user's emergency call.
    try { await submitPosition(await captureLocation()); } catch (err) { showError(err.message); }
  });
})();
