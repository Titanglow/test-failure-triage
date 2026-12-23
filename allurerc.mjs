// Allure 3 설정: evals/ 결과를 HTML 파일 하나로 만든다 (내려받아 바로 열 수 있게).
//   pytest evals -p no:randomly --alluredir allure-results
//   npx allure generate allure-results -o allure-report
export default {
  name: "test-failure-triage: 케이스별 분류 결과",
  output: "./allure-report",
  plugins: {
    awesome: {
      options: {
        singleFile: true,
        reportLanguage: "en",
        groupBy: ["parentSuite", "suite", "subSuite"],
      },
    },
  },
};
