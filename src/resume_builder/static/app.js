(function () {
  "use strict";

  const form = document.getElementById("resume-form");
  const status = document.getElementById("save-status");
  const downloadLink = document.getElementById("download-pdf");

  function setStatus(message) {
    status.textContent = message;
  }

  function clearErrors() {
    document.querySelectorAll(".field-error").forEach(function (element) {
      element.textContent = "";
    });
  }

  function showError(field, message) {
    let input = document.querySelector('[name="' + field + '"]');
    if (!input) {
      const match = /^([^.]+)\.(\d+)\.(.+)$/.exec(field);
      if (match) {
        const section = match[1];
        const index = match[2];
        const key = match[3];
        input = document.querySelector(
          '[name="' + section + '[' + index + '].' + key + '"]'
        );
      }
    }

    if (!input) {
      setStatus(message);
      return;
    }

    let error = input.parentElement.querySelector(".field-error");
    if (!error) {
      error = document.createElement("span");
      error.className = "field-error";
      input.insertAdjacentElement("afterend", error);
    }
    error.textContent = message;
  }

  function reindexRows(sectionName) {
    const container = document.getElementById(sectionName + "-rows");
    const rows = container.querySelectorAll(".entry-row");

    rows.forEach(function (row, index) {
      row.querySelectorAll("input, textarea").forEach(function (input) {
        input.name = input.name.replace(
          new RegExp("^" + sectionName + "\\[\\d+\\]"),
          sectionName + "[" + index + "]"
        );
        if (input.id) {
          input.id = input.id.replace(/-\d+$/, "-" + index);
        }
      });
      row.querySelectorAll("label").forEach(function (label) {
        if (label.htmlFor) {
          label.htmlFor = label.htmlFor.replace(/-\d+$/, "-" + index);
        }
      });
    });

    document.getElementById("add-" + sectionName).disabled = rows.length >= 10;
  }

  function resetRow(row) {
    row.querySelectorAll("input, textarea").forEach(function (input) {
      if (input.type === "checkbox") {
        input.checked = false;
      } else {
        input.value = "";
      }
    });
    const endInput = row.querySelector('[name$=".endDate"]');
    if (endInput) {
      endInput.disabled = false;
    }
  }

  function removeRow(row, sectionName) {
    const container = document.getElementById(sectionName + "-rows");
    if (container.querySelectorAll(".entry-row").length === 1) {
      resetRow(row);
    } else {
      row.remove();
    }
    reindexRows(sectionName);
  }

  function addRow(sectionName) {
    const container = document.getElementById(sectionName + "-rows");
    const rows = container.querySelectorAll(".entry-row");
    if (rows.length >= 10) {
      return;
    }

    const clone = rows[0].cloneNode(true);
    resetRow(clone);
    container.appendChild(clone);
    bindRow(clone, sectionName);
    reindexRows(sectionName);
  }

  function bindCurrentRole(row) {
    const checkbox = row.querySelector(".current-role");
    if (!checkbox) {
      return;
    }
    const endInput = row.querySelector('[name$=".endDate"]');
    if (!endInput) {
      return;
    }

    function updateEndDate() {
      if (checkbox.checked) {
        endInput.value = "";
        endInput.disabled = true;
      } else {
        endInput.disabled = false;
      }
    }

    checkbox.addEventListener("change", updateEndDate);
    updateEndDate();
  }

  function bindRow(row, sectionName) {
    row.querySelector(".remove-entry").addEventListener("click", function () {
      removeRow(row, sectionName);
    });
    bindCurrentRole(row);
  }

  ["experience", "education"].forEach(function (sectionName) {
    document.querySelectorAll(
      "#" + sectionName + "-rows .entry-row"
    ).forEach(function (row) {
      bindRow(row, sectionName);
    });

    document
      .getElementById("add-" + sectionName)
      .addEventListener("click", function () {
        addRow(sectionName);
      });
    reindexRows(sectionName);
  });

  function collectOptionalValue(input) {
    return input.value === "" ? null : input.value;
  }

  function collectExperience() {
    return Array.from(
      document.querySelectorAll("#experience-rows .entry-row")
    ).map(function (row) {
      const company = row.querySelector('[name$=".company"]').value;
      const title = row.querySelector('[name$=".title"]').value;
      const startDate = row.querySelector('[name$=".startDate"]').value;
      const endDate = row.querySelector('[name$=".endDate"]');
      const current = row.querySelector(".current-role").checked;
      const description = row.querySelector('[name$=".description"]').value;

      if (
        !company &&
        !title &&
        !startDate &&
        !endDate.value &&
        !current &&
        !description
      ) {
        return null;
      }

      return {
        company: company,
        title: title,
        startDate: startDate,
        endDate: collectOptionalValue(endDate),
        current: current,
        description: collectOptionalValue(
          row.querySelector('[name$=".description"]')
        )
      };
    }).filter(function (entry) {
      return entry !== null;
    });
  }

  function collectEducation() {
    return Array.from(
      document.querySelectorAll("#education-rows .entry-row")
    ).map(function (row) {
      const institution = row.querySelector('[name$=".institution"]').value;
      const degree = row.querySelector('[name$=".degree"]').value;
      const fieldOfStudy = row.querySelector('[name$=".fieldOfStudy"]').value;
      const startDate = row.querySelector('[name$=".startDate"]').value;
      const endDate = row.querySelector('[name$=".endDate"]').value;

      if (
        !institution &&
        !degree &&
        !fieldOfStudy &&
        !startDate &&
        !endDate
      ) {
        return null;
      }

      return {
        institution: institution,
        degree: degree,
        fieldOfStudy: collectOptionalValue(
          row.querySelector('[name$=".fieldOfStudy"]')
        ),
        startDate: startDate,
        endDate: collectOptionalValue(
          row.querySelector('[name$=".endDate"]')
        )
      };
    }).filter(function (entry) {
      return entry !== null;
    });
  }

  function collectResume() {
    return {
      personalInfo: {
        name: document.getElementById("name").value,
        email: document.getElementById("email").value,
        phone: collectOptionalValue(document.getElementById("phone")),
        location: collectOptionalValue(document.getElementById("location")),
        linkedin: collectOptionalValue(document.getElementById("linkedin")),
        website: collectOptionalValue(document.getElementById("website"))
      },
      summary: collectOptionalValue(document.getElementById("summary")),
      skills: collectOptionalValue(document.getElementById("skills")),
      experience: collectExperience(),
      education: collectEducation()
    };
  }

  function validateRequiredFields() {
    const errors = [];
    const personalFields = [
      ["personalInfo.name", "name"],
      ["personalInfo.email", "email"]
    ];
    personalFields.forEach(function (item) {
      const field = item[0];
      const input = document.getElementById(item[1]);
      if (!input.value.trim()) {
        errors.push({field: field, message: "This field is required"});
      }
    });

    ["experience", "education"].forEach(function (sectionName) {
      document
        .querySelectorAll("#" + sectionName + "-rows .entry-row")
        .forEach(function (row, index) {
          const fields = sectionName === "experience"
            ? ["company", "title", "startDate"]
            : ["institution", "degree", "startDate"];
          const hasValue = Array.from(
            row.querySelectorAll("input, textarea")
          ).some(function (input) {
            return input.type === "checkbox"
              ? input.checked
              : input.value.trim() !== "";
          });
          if (!hasValue) {
            return;
          }
          fields.forEach(function (fieldName) {
            const input = row.querySelector('[name$=".' + fieldName + '"]');
            if (!input.value.trim()) {
              errors.push({
                field: sectionName + "." + index + "." + fieldName,
                message: "This field is required"
              });
            }
          });
        });
    });
    return errors;
  }

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearErrors();
    const requiredErrors = validateRequiredFields();
    if (requiredErrors.length > 0) {
      requiredErrors.forEach(function (error) {
        showError(error.field, error.message);
      });
      setStatus("Resume not saved.");
      return;
    }
    setStatus("Saving...");

    try {
      const response = await fetch("/api/resume", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(collectResume())
      });
      const body = await response.json();

      if (response.status === 422) {
        (body.errors || []).forEach(function (error) {
          showError(error.field, error.message);
        });
        setStatus("Resume not saved.");
        return;
      }
      if (!response.ok) {
        setStatus(body.detail || "Could not save resume.");
        return;
      }

      setStatus("Saved");
      if (downloadLink) {
        downloadLink.removeAttribute("aria-disabled");
        downloadLink.removeAttribute("tabindex");
      }
    } catch (error) {
      setStatus("Could not save resume.");
    }
  });

  const clearButton = document.getElementById("clear-resume");
  clearButton.addEventListener("click", async function () {
    if (!window.confirm("Clear the saved resume?")) {
      return;
    }

    try {
      const response = await fetch("/api/resume", {method: "DELETE"});
      if (!response.ok) {
        const body = await response.json();
        setStatus(body.detail || "Could not clear resume.");
        return;
      }

      form.reset();
      ["experience", "education"].forEach(function (sectionName) {
        const container = document.getElementById(sectionName + "-rows");
        const rows = Array.from(container.querySelectorAll(".entry-row"));
        rows.slice(1).forEach(function (row) {
          row.remove();
        });
        resetRow(container.querySelector(".entry-row"));
        reindexRows(sectionName);
      });
      clearErrors();
      setStatus("Resume cleared.");
      if (downloadLink) {
        downloadLink.setAttribute("aria-disabled", "true");
        downloadLink.setAttribute("tabindex", "-1");
      }
    } catch (error) {
      setStatus("Could not clear resume.");
    }
  });

  if (downloadLink) {
    downloadLink.addEventListener("click", function (event) {
      if (downloadLink.getAttribute("aria-disabled") === "true") {
        event.preventDefault();
        setStatus("Save your resume first");
      }
    });
  }
})();
