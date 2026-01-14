async function loadStates() {
  const response = await fetch(
    "https://servicodados.ibge.gov.br/api/v1/localidades/estados?orderBy=nome"
  );
  const states = await response.json();

  const stateSelect = document.getElementById("estado");
  stateSelect.innerHTML = '<option value="">Selecione um Estado</option>';
  states.forEach((estado) => {
    stateSelect.innerHTML += `<option value="${estado.sigla}">${estado.nome}</option>`;
  });
}

async function loadCities(stateAcronym) {
  if (!stateAcronym) {
    document.getElementById("cidade").innerHTML =
      '<option value="">Selecione uma Cidade</option>';
    return;
  }

  const response = await fetch(
    `https://servicodados.ibge.gov.br/api/v1/localidades/estados/${stateAcronym}/municipios`
  );
  const cities = await response.json();

  const citiesSelect = document.getElementById("municipio");
  citiesSelect.innerHTML = '<option value="">Selecione uma Cidade</option>';
  cities.forEach((cidade) => {
    citiesSelect.innerHTML += `<option value="${cidade.nome}">${cidade.nome}</option>`;
  });
}

document.addEventListener("DOMContentLoaded", function () {
  const categoriaInscricao = document.getElementById('categoria_inscricao');
  const productFields = document.getElementById('product-fields');

  function toggleProductFields() {
    if (categoriaInscricao.value) {
      productFields.style.display = 'block';
    } else {
      productFields.style.display = 'none';
    }
  }

  categoriaInscricao.addEventListener('change', toggleProductFields);

  toggleProductFields();
  loadStates();
});

const handlePhone = (event) => {
  let input = event.target;
  input.value = phoneMask(input.value);
};

const phoneMask = (value) => {
  if (!value) return "";
  value = value.replace(/\D/g, "");
  value = value.replace(/(\d{2})(\d)/, "($1) $2");
  value = value.replace(/(\d)(\d{4})$/, "$1-$2");
  return value;
};

const handleCep = (event) => {
  let input = event.target;
  input.value = cepMask(input.value);
};

const cepMask = (value) => {
  if (!value) return "";
  value = value.replace(/\D/g, "");
  value = value.replace(/(\d{5})(\d{3})/, "$1-$2");
  return value;
};

const handleCpfCnpj = (event) => {
  let input = event.target;
  input.value = cpfCnpjMask(input.value);
};

const cpfCnpjMask = (value) => {
  if (!value) return "";
  value = value.replace(/\D/g, "");
  if (value.length <= 11) {
    value = value.replace(/(\d{3})(\d)/, "$1.$2");
    value = value.replace(/(\d{3})(\d)/, "$1.$2");
    value = value.replace(/(\d{3})(\d{1,2})$/, "$1-$2");
  } else {
    value = value.replace(/(\d{2})(\d)/, "$1.$2");
    value = value.replace(/(\d{3})(\d)/, "$1.$2");
    value = value.replace(/(\d{3})(\d)/, "$1/$2");
    value = value.replace(/(\d{4})(\d{1,2})$/, "$1-$2");
  }
  return value;
};

async function checkCpfCnpj() {
  let cpfCnpj = document.getElementById("cpf_cnpj").value;
 
  if (!cpfCnpj) return;

  try {
    const response = await fetch(`/azeite/check-cpf-cnpj?cpf_cnpj=${cpfCnpj}`);
    const { data } = await response.json();
    if (data) {
      if (!data.confirmacao) {
        Swal.fire({
          title: 'Confirmação de Inscrição',
          text: 'Você já está inscrito, mas ainda não confirmou sua inscrição. Por favor, verificar link de confirmação enviado por e-mail.',
          icon: 'warning',
        })
      }

      if (data.num_categorias >= 3) {
        window.location.href = `/confirmacao/${data.id}`;
        return;
      }
      const userInfoContainer = document.getElementById('user-info-container');
      userInfoContainer.innerHTML = `
      <div class="user-info">
        <class="form-group">
          <p><strong>Nome:</strong> ${data.nome}</p>
          <p><strong>CPF/CNPJ:</strong> ${data.cpf_cnpj}</p>
          <p><strong>E-mail:</strong> ${data.email}</p>
          <p><strong>Nome da Agroindústria:</strong> ${data.nome_agroindustria}</p>
          <p><strong>Endereço da Agroindústria:</strong> ${data.endereco_agroindustria}</p>
        </div>
      </div>
      `;

      const categoriesSelect = document.getElementById('nova_categoria_inscricao');
      const categorias = data.categorias;
    
      for (let i = categoriesSelect.options.length - 1; i >= 0; i--) {
        if (categorias.some(categoria => categoria.categoria_inscricao === categoriesSelect.options[i].value)) {
          categoriesSelect.remove(i);
        }
      }

      document.getElementById('inscricaoForm').style.display = 'none';
      document.getElementById('inscricao_id').value = data.id;
      document.getElementById('categoriaForm').style.display = 'block';
    }
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Erro Interno",
      text: "Desculpe, ocorreu um problema ao processar sua solicitação. Por favor, tente novamente mais tarde ou entre em contato com o suporte.",
    });
  }
}

const swalMessages = {
  success: {
    icon: "success",
    title: "Inscrição realizada!",
    text: 'Foi enviado um link de confirmação para o e-mail fornecido.',
  },
  error: {
    icon: "error",
    title: "Oops...",
    text: "Erro ao enviar formulário. Tente novamente mais tarde.",
  }
}

document.getElementById("inscricaoForm").addEventListener("submit", function (event) {
  event.preventDefault();
  
  var form = this;
  const capacidadeProdutivaAnual = form.querySelector("#capacidade_produtiva_anual");
  const valorComercial = form.querySelector("#valor_comercial");

  const formData = new FormData(form);

  if (capacidadeProdutivaAnual.value) {
    formData.set("capacidade_produtiva_anual", `${capacidadeProdutivaAnual.value}KG`);
  }
  if (valorComercial.value) {
    formData.set("valor_comercial", `R$${valorComercial.value}`);
  }
  console.log('formData', Array.from(formData.entries()));

  fetch(form.action, {
    method: form.method,
    body: formData,
  })
    .then(function (response) {
      console.log('res', response);
      if (response.status === 200) {
        Swal.fire(swalMessages.success).then(function () {
          //location.reload();
        });
      }else {
        Swal.fire(swalMessages.error);
      }
    })
    .catch(function (error) {
      console.log('error', error);
      console.log(error);
      Swal.fire(swalMessages.error);
    });
});

document.getElementById("categoriaForm").addEventListener("submit", function (event) {
  event.preventDefault();
  
  var form = this;
  const capacidadeProdutivaAnual = form.querySelector("#capacidade_produtiva_anual");
  const valorComercial = form.querySelector("#valor_comercial");

  const formData = new FormData(form);

  if (capacidadeProdutivaAnual.value) {
    formData.set("capacidade_produtiva_anual", `${capacidadeProdutivaAnual.value}KG`);
  }
   if (valorComercial.value) {
    formData.set("valor_comercial", `R$${valorComercial.value}`);
  }

  fetch(form.action, {
    method: form.method,
    body: formData,
  })
    .then(function (response) {
      if (response.status === 200) {
        Swal.fire({
          icon: "success",
          title: "Nova categoria adicionada!",
        }).then(function () {
          location.reload();
        });
      } else {

        Swal.fire(swalMessages.error);
      }
    })
    .catch(function (error) {
      Swal.fire(swalMessages.error);
    });
});

document.querySelectorAll('input[name="compra_materia_prima"]').forEach(r => {
  r.addEventListener('change', e => {
    const show = e.target.value === 'true';
    const div = document.getElementById('materias-container');
    const input = document.getElementById('materias_primas_compradas');
    if (show) { div.style.display = 'block'; input.setAttribute('required','required'); }
    else { div.style.display = 'none'; input.removeAttribute('required'); input.value = ''; }
  });
});