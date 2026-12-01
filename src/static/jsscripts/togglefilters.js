const divFilter = document.getElementById("divfilter");
const filterBox = document.getElementById("filter-box");
const txtError = document.getElementById("txterror");

const toggleBtn = document.getElementById("btntoggle");
const updateBtn = document.getElementById("btnupdate");

const file = document.getElementById("txtfilename").value.trim();

fetch(`/static/${encodeURIComponent(file)}`)
  .then(response => {
    if (!response.ok) throw new Error(`Could not load ${file}: ${response.status}`);
    return response.text();
  })
  .then(html => {
    divFilter.innerHTML = html;
  })
  .catch(error => {
    txtError.value = error.message;
  });

toggleBtn.addEventListener('click', () => {
    const isHidden = filterBox.classList.toggle('hide');
    toggleBtn.setAttribute("aria-expanded", String(!isHidden));
});

updateBtn.addEventListener('click', async (event) => {
    if (!(event.target instanceof Element) ||
        !event.target.closest("#btnupdate"))
    {
        return;
    }

    const filters = {
        type: divFilter.querySelector("#seltype").value.trim(),
        author: divFilter.querySelector("#txtauthor").value.trim(),
        publishing_year: divFilter.querySelector("#txtpub_year").value.trim(),
        title: divFilter.querySelector("#txttitle").value.trim()
    };

    try
    {
        const response = await fetch("/update_mainview", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(filters)
        });

        const html = await response.text();

        if (!response.ok)
        {
            throw new Error(html || `Request failed: ${response.status}`);
        }

        const updatedPage = new DOMParser().parseFromString(html, "text/html");
        const updatedResults = updatedPage.querySelector("#reference-results");
        const currentResults = document.querySelector("#reference-results");

        if (!updatedResults || !currentResults)
        {
            throw new Error("The response did not contain reference results.");
        }

        // Use result to update the main view.
        currentResults.replaceWith(updatedResults);
        document.dispatchEvent(new Event("referencesupdated"));
    }
    catch (error)
    {
        txtError.value = error.message;
    }

});
