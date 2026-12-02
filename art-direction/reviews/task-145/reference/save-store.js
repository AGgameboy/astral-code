// A single IndexedDB read/write transaction compares and writes the save.
// localStorage is a legacy import source and a best-effort compatibility mirror.
const saveStore = (() => {
  let connection;
  function open() {
    if (connection) return connection;
    connection = new Promise((resolve,reject) => {
      const request = indexedDB.open('astral-137-saves',1);
      request.onupgradeneeded = () => request.result.createObjectStore('slots');
      request.onsuccess = () => {
        const db = request.result;
        db.onversionchange = () => { db.close(); connection = undefined; };
        resolve(db);
      };
      request.onerror = () => reject(request.error);
      request.onblocked = () => reject(new Error('Save database upgrade blocked'));
    }).catch(error => { connection = undefined; throw error; });
    return connection;
  }

  async function read(key) {
    const db = await open();
    return new Promise((resolve,reject) => {
      const request = db.transaction('slots').objectStore('slots').get(key);
      request.onsuccess = () => {
        const record = request.result;
        resolve(record === undefined ? null : record === null ? {} : record);
      };
      request.onerror = () => reject(request.error);
    });
  }

  async function write(key,revision,payload) {
    const db = await open();
    return new Promise((resolve,reject) => {
      const transaction = db.transaction('slots','readwrite');
      const slots = transaction.objectStore('slots');
      const request = slots.get(key);
      let committed = null;
      request.onsuccess = () => {
        const current = request.result;
        if (!Number.isSafeInteger(revision) || revision < 0 || revision >= Number.MAX_SAFE_INTEGER - 1 ||
            (current === undefined ? 0 : current?.revision) !== revision) return;
        committed = {revision:revision+1,payload};
        slots.put(committed,key);
      };
      transaction.oncomplete = () => resolve(committed);
      transaction.onabort = () => reject(transaction.error ?? new Error('Save transaction aborted'));
    });
  }

  return {read,write};
})();
