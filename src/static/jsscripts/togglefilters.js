const divFilter = document.getElementById("divfilter");
const filterBox = document.getElementById("filter-box");
const txtError = document.getElementById("txterror");

const toggleBtn = document.getElementById("btntoggle");
const updateBtn = document.getElementById("btnupdate");

const file = document.getElementById("txtfilename").value.trim();
const filterControls = [
    { checkbox: "#cbtype", input: "#seltype" },
    { checkbox: "#cbauthor", input: "#txtauthor" },
    { checkbox: "#cbpub_year", input: "#txtpub_year" },
    { checkbox: "#cbtitle", input: "#txttitle" }
];

fetch(`/static/${encodeURIComponent(file)}`)
  .then(response => {
    if (!response.ok) throw new Error(`Could not load ${file}: ${response.status}`);
    return response.text();
  })
  .then(html => {
    divFilter.innerHTML = html;
    filterControls.forEach(({ checkbox, input }) => {
        const checkboxElement = divFilter.querySelector(checkbox);
        const inputElement = divFilter.querySelector(input);
        inputElement.disabled = !checkboxElement.checked;
        checkboxElement.addEventListener("change", () => {
            inputElement.disabled = !checkboxElement.checked;
        });
    });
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

    const readFilter = (checkbox, input) => ({
        enabled: divFilter.querySelector(checkbox).checked,
        value: divFilter.querySelector(input).value.trim()
    });
    const filters = {
        type: readFilter("#cbtype", "#seltype"),
        author: readFilter("#cbauthor", "#txtauthor"),
        publishing_year: readFilter("#cbpub_year", "#txtpub_year"),
        title: readFilter("#cbtitle", "#txttitle")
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
