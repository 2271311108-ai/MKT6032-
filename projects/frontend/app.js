// 全局变量
let reviewFile = null;
let schemeFile = null;
let analysisResults = null;

// DOM 元素
const reviewFileInput = document.getElementById('reviewFileInput');
const schemeFileInput = document.getElementById('schemeFileInput');
const reviewDropZone = document.getElementById('reviewDropZone');
const schemeDropZone = document.getElementById('schemeDropZone');
const reviewFileName = document.getElementById('reviewFileName');
const schemeFileName = document.getElementById('schemeFileName');
const startAnalysisBtn = document.getElementById('startAnalysisBtn');
const progressSection = document.getElementById('progressSection');
const progressBar = document.getElementById('progressBar');
const progressText = document.getElementById('progressText');
const progressPercent = document.getElementById('progressPercent');
const currentStep = document.getElementById('currentStep');
const resultsSection = document.getElementById('resultsSection');
const chatInput = document.getElementById('chatInput');
const sendChatBtn = document.getElementById('sendChatBtn');
const chatMessages = document.getElementById('chatMessages');
const status = document.getElementById('status');

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    setupFileUpload();
    setupQuickQuestions();
    setupModal();
});

// 设置文件上传
function setupFileUpload() {
    // 客户评论文件
    reviewDropZone.addEventListener('click', () => reviewFileInput.click());
    reviewDropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        reviewDropZone.classList.add('border-blue-500');
    });
    reviewDropZone.addEventListener('dragleave', () => {
        reviewDropZone.classList.remove('border-blue-500');
    });
    reviewDropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        reviewDropZone.classList.remove('border-blue-500');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleReviewFile(files[0]);
        }
    });
    reviewFileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleReviewFile(e.target.files[0]);
        }
    });

    // 标签scheme文件
    schemeDropZone.addEventListener('click', () => schemeFileInput.click());
    schemeDropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        schemeDropZone.classList.add('border-blue-500');
    });
    schemeDropZone.addEventListener('dragleave', () => {
        schemeDropZone.classList.remove('border-blue-500');
    });
    schemeDropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        schemeDropZone.classList.remove('border-blue-500');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleSchemeFile(files[0]);
        }
    });
    schemeFileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleSchemeFile(e.target.files[0]);
        }
    });

    // 开始分析按钮
    startAnalysisBtn.addEventListener('click', startAnalysis);

    // 聊天功能
    sendChatBtn.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
}

// 处理客户评论文件
function handleReviewFile(file) {
    reviewFile = file;
    reviewFileName.textContent = file.name;
    reviewFileName.classList.remove('hidden');
    checkReadyToAnalyze();
}

// 处理标签scheme文件
function handleSchemeFile(file) {
    schemeFile = file;
    schemeFileName.textContent = file.name;
    schemeFileName.classList.remove('hidden');
    checkReadyToAnalyze();
}

// 检查是否可以开始分析
function checkReadyToAnalyze() {
    if (reviewFile && schemeFile) {
        startAnalysisBtn.disabled = false;
    }
}

// 开始分析
async function startAnalysis() {
    if (!reviewFile || !schemeFile) {
        alert('请先上传两个文件');
        return;
    }

    // 禁用按钮，显示进度
    startAnalysisBtn.disabled = true;
    progressSection.classList.remove('hidden');
    status.textContent = '分析中...';
    status.classList.remove('text-green-600');
    status.classList.add('text-yellow-600');

    // 模拟进度（实际项目中应该调用后端API）
    const steps = [
        { text: '正在上传文件...', percent: 10 },
        { text: '正在清洗数据...', percent: 25 },
        { text: '正在进行语义匹配...', percent: 40 },
        { text: '正在计算情感评分...', percent: 55 },
        { text: '正在集成数据...', percent: 70 },
        { text: '正在生成图表...', percent: 80 },
        { text: '正在生成报告...', percent: 90 },
        { text: '完成！', percent: 100 }
    ];

    for (let i = 0; i < steps.length; i++) {
        await sleep(800);
        updateProgress(steps[i].text, steps[i].percent);
        currentStep.textContent = `步骤 ${i + 1}/${steps.length}`;
    }

    // 显示结果
    showResults();
    
    // 恢复状态
    startAnalysisBtn.disabled = false;
    status.textContent = '完成';
    status.classList.remove('text-yellow-600');
    status.classList.add('text-green-600');
}

// 更新进度
function updateProgress(text, percent) {
    progressText.textContent = text;
    progressPercent.textContent = percent + '%';
    progressBar.style.width = percent + '%';
}

// 显示结果
function showResults() {
    resultsSection.classList.remove('hidden');

    // 模拟数据（实际项目中应该从后端获取）
    const mockData = {
        totalReviews: 396,
        totalMentions: 1245,
        totalNegative: 89,
        negativeRate: 7.15,
        mentionData: {
            labels: ['价格合理性', '做工质量', '舒适度', '外观设计', '尺码合适度'],
            data: [245, 198, 187, 165, 142]
        },
        negativeData: {
            labels: ['价格合理性', '尺码合适度', '做工质量', '舒适度', '外观设计'],
            data: [32, 28, 15, 9, 5]
        }
    };

    // 更新数据概览
    document.getElementById('totalReviews').textContent = mockData.totalReviews;
    document.getElementById('totalMentions').textContent = mockData.totalMentions;
    document.getElementById('totalNegative').textContent = mockData.totalNegative;
    document.getElementById('negativeRate').textContent = mockData.negativeRate + '%';

    // 生成图表
    createCharts(mockData);

    // 设置下载按钮
    setupDownloadButtons();
}

// 创建图表
function createCharts(data) {
    // 标签提及次数图表
    const mentionCtx = document.getElementById('mentionChart').getContext('2d');
    new Chart(mentionCtx, {
        type: 'bar',
        data: {
            labels: data.mentionData.labels,
            datasets: [{
                label: '提及次数',
                data: data.mentionData.data,
                backgroundColor: 'rgba(59, 130, 246, 0.8)',
                borderColor: 'rgba(59, 130, 246, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });

    // 负面评价分布图表
    const negativeCtx = document.getElementById('negativeChart').getContext('2d');
    new Chart(negativeCtx, {
        type: 'doughnut',
        data: {
            labels: data.negativeData.labels,
            datasets: [{
                data: data.negativeData.data,
                backgroundColor: [
                    'rgba(239, 68, 68, 0.8)',
                    'rgba(249, 115, 22, 0.8)',
                    'rgba(234, 179, 8, 0.8)',
                    'rgba(34, 197, 94, 0.8)',
                    'rgba(59, 130, 246, 0.8)'
                ]
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// 设置下载按钮
function setupDownloadButtons() {
    document.getElementById('downloadIntegratedBtn').addEventListener('click', () => {
        alert('下载集成数据库');
        // 实际项目中应该调用后端API下载文件
    });

    document.getElementById('downloadReplyBtn').addEventListener('click', () => {
        alert('下载自动回复');
    });

    document.getElementById('downloadPptBtn').addEventListener('click', () => {
        alert('下载PPT报告');
    });

    document.getElementById('downloadScriptBtn').addEventListener('click', () => {
        showVideoScript();
    });
}

// 显示视频脚本
function showVideoScript() {
    const modal = document.getElementById('scriptModal');
    const scriptContent = document.getElementById('scriptContent');

    // 模拟脚本内容
    scriptContent.innerHTML = `
        <h2>开场</h2>
        <p>各位管理团队成员，大家好。今天我们针对最新收集的用户评论进行分析汇报...</p>
        
        <h2>数据概览</h2>
        <p>本次我们一共收集到有效用户评论396条...</p>
        
        <h2>SWOT分析</h2>
        <h3>优势</h3>
        <p>1. 当前仅有少量维度出现负面反馈...</p>
        
        <h3>劣势</h3>
        <p>1. 没有突出的用户正向好评特征...</p>
        
        <h3>机会</h3>
        <p>1. 当前负面问题暴露早，可以快速调整优化...</p>
        
        <h3>威胁</h3>
        <p>1. 如果不及时处理已发现的问题...</p>
        
        <h2>行动建议</h2>
        <h3>短期（1-3个月）</h3>
        <p>1. 针对已经反馈尺码不合适的用户...</p>
        
        <h3>中期（3-6个月）</h3>
        <p>1. 基于优化后的尺码和价格策略...</p>
        
        <h3>长期（6-12个月）</h3>
        <p>1. 基于持续的用户反馈，迭代产品设计...</p>
        
        <h2>结尾</h2>
        <p>本次我们基于现有评论，提前发现了价格和尺码两个维度的用户问题...</p>
    `;

    modal.classList.remove('hidden');
    modal.classList.add('flex');
}

// 设置模态框
function setupModal() {
    const modal = document.getElementById('scriptModal');
    const closeBtn = document.getElementById('closeScriptModal');

    closeBtn.addEventListener('click', () => {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
    });

    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.add('hidden');
            modal.classList.remove('flex');
        }
    });
}

// 发送聊天消息
async function sendChatMessage() {
    const message = chatInput.value.trim();
    if (!message) return;

    // 添加用户消息
    addChatMessage(message, 'user');
    chatInput.value = '';

    // 模拟AI回复（实际项目中应该调用后端API）
    await sleep(1000);
    
    // 根据问题类型生成回复
    let response = '';
    if (message.includes('提及') && message.includes('做工质量')) {
        response = '提及做工质量的评论数为198条。';
    } else if (message.includes('负面') && message.includes('占比')) {
        response = '负面评论占比为7.15%。';
    } else if (message.includes('尺码') && message.includes('舒适度')) {
        response = '各尺码的舒适度评分平均值：S: 0.75, M: 0.68, L: 0.62, XL: 0.58。';
    } else {
        response = '我理解您的问题，但需要更具体的查询条件。您可以问：提及某标签的评论数、负面评论占比、各维度的平均评分等。';
    }

    addChatMessage(response, 'bot');
}

// 添加聊天消息
function addChatMessage(message, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message flex';

    if (type === 'user') {
        messageDiv.innerHTML = `
            <div class="ml-auto mr-2">
                <div class="bg-blue-600 text-white p-3 rounded-lg shadow-sm max-w-xs">
                    <p class="text-sm">${message}</p>
                </div>
            </div>
            <div class="w-8 h-8 bg-gray-300 rounded-full flex items-center justify-center flex-shrink-0">
                <svg class="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
                </svg>
            </div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center mr-2 flex-shrink-0">
                <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path>
                </svg>
            </div>
            <div class="bg-white p-3 rounded-lg shadow-sm max-w-xs">
                <p class="text-sm text-gray-700">${message}</p>
            </div>
        `;
    }

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// 设置快捷问题
function setupQuickQuestions() {
    const quickQuestions = document.querySelectorAll('.quick-question');
    quickQuestions.forEach(btn => {
        btn.addEventListener('click', () => {
            chatInput.value = btn.textContent;
            sendChatMessage();
        });
    });
}

// 工具函数：睡眠
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
