from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from apps.users.models import User, DeveloperApplication
from apps.cases.models import ProofCase
from apps.prompts.models import PromptTemplate
from apps.proofs.models import ProofGeneration, ProofValidation
from apps.notes.models import Note


class Command(BaseCommand):
    help = '初始化系统数据'

    def handle(self, *args, **options):
        self.stdout.write('开始初始化数据...')

        # 创建管理员
        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@cryptool.com',
                'password': make_password('admin123'),
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'bio': '系统管理员',
            }
        )
        self.stdout.write(f'管理员账号: admin / admin123')

        # 创建开发者
        dev1, _ = User.objects.get_or_create(
            username='developer1',
            defaults={
                'email': 'dev1@cryptool.com',
                'password': make_password('dev123'),
                'role': 'developer',
                'bio': '密码学协议形式化验证研究员，专注于UC框架下的可组合安全证明',
            }
        )
        dev2, _ = User.objects.get_or_create(
            username='developer2',
            defaults={
                'email': 'dev2@cryptool.com',
                'password': make_password('dev123'),
                'role': 'developer',
                'bio': '信息安全博士，研究方向为密码学规约证明与零知识证明',
            }
        )
        self.stdout.write(f'开发者账号: developer1/dev123, developer2/dev123')

        # 创建普通用户
        users = []
        user_data = [
            ('zhangsan', 'zhangsan@example.com', '密码学研究生，研究方向为公钥密码体制安全性分析'),
            ('lisi', 'lisi@example.com', '信息安全专业本科生，对密码学证明方法论感兴趣'),
            ('wangwu', 'wangwu@example.com', '网络安全工程师，学习密码学形式化方法'),
            ('zhaoliu', 'zhaoliu@example.com', '数学系研究生，研究代数结构在密码学中的应用'),
            ('sunqi', 'sunqi@example.com', '密码学爱好者，自学可组合安全理论'),
        ]
        for uname, uemail, ubio in user_data:
            u, _ = User.objects.get_or_create(
                username=uname,
                defaults={
                    'email': uemail,
                    'password': make_password('user123'),
                    'role': 'user',
                    'bio': ubio,
                }
            )
            users.append(u)
        self.stdout.write(f'普通用户账号: zhangsan/user123 等5个用户')

        # 创建证明案例
        cases_data = [
            {
                'title': 'RSA加密方案的IND-CPA安全性规约证明',
                'description': '本案例展示了如何通过规约证明方法，将RSA加密方案的IND-CPA安全性归约到RSA困难问题。',
                'content': '''定理：如果RSA问题是困难的，则RSA-OAEP加密方案满足IND-CPA安全性。

证明思路：
1. 假设存在一个PPT敌手A能以不可忽略的优势攻破RSA-OAEP的IND-CPA安全性
2. 构造一个规约算法B，利用敌手A来解决RSA问题
3. 规约算法B的构造：
   - B接收RSA挑战(N, e, y)，其中y = x^e mod N
   - B模拟IND-CPA安全实验给敌手A
   - B使用随机预言机编程技术处理Hash查询
   - 当A输出猜测bit b'时，B从A的查询记录中提取x的信息
4. 分析B的成功概率：Pr[B成功] >= Pr[A成功] - negl(n)
5. 若A的优势不可忽略，则B解决RSA问题的概率也不可忽略，矛盾

关键逻辑节点：
- 模拟的不可区分性：B模拟的实验与真实实验统计不可区分
- 随机预言机假设下的编程自由度
- 概率分析的严格性''',
                'proof_type': 'reduction',
                'background': 'RSA加密是最经典的公钥加密方案之一。IND-CPA安全性要求敌手在选择明文攻击下无法区分两个消息的密文。',
                'logic_framework': '规约证明框架：假设安全定义被打破 -> 构造规约算法 -> 利用攻击者解决困难问题 -> 矛盾',
                'applicable_scenario': '适用于基于困难问题假设的公钥加密方案安全性证明',
                'key_points': '规约算法的构造是核心，需要确保模拟的完美性和概率分析的准确性',
                'author': dev1,
                'status': 'approved',
                'view_count': 156,
            },
            {
                'title': 'Diffie-Hellman密钥交换的UC安全性证明',
                'description': '在UC框架下证明Diffie-Hellman密钥交换协议的可组合安全性，展示理想函数与真实协议的不可区分性。',
                'content': '''定理：在DDH假设下，Diffie-Hellman密钥交换协议UC-实现了理想密钥交换功能F_KE。

证明框架：
1. 定义理想功能F_KE：
   - F_KE接收双方的会话请求
   - 随机选择密钥k并分发给双方
   - 通知模拟器交换发生（不泄露密钥）

2. 构造模拟器S：
   - S在环境Z看来，模拟真实协议的执行
   - S不知道真实密钥，使用随机值替代
   - S处理腐败参与方的情况

3. 不可区分性证明（混合论证）：
   Game 0: 真实世界执行
   Game 1: 用g^{ab}替换为随机值（DDH假设）
   Game 2: 理想世界执行
   
   |Pr[Z输出1 in Game 0] - Pr[Z输出1 in Game 2]| <= Adv_DDH + negl(n)

4. 结论：真实世界与理想世界在计算上不可区分''',
                'proof_type': 'composable',
                'background': 'UC（通用可组合性）框架是Canetti在2001年提出的安全分析框架，允许协议在任意组合下保持安全性。',
                'logic_framework': 'UC证明框架：定义理想功能 -> 构造模拟器 -> 混合论证证明不可区分性',
                'applicable_scenario': '适用于需要在组合环境下保证安全性的密钥交换协议',
                'key_points': '模拟器构造需处理所有腐败场景，混合论证需严格关联DDH假设',
                'author': dev1,
                'status': 'approved',
                'view_count': 203,
            },
            {
                'title': 'ElGamal加密方案的语义安全性规约证明',
                'description': '通过将ElGamal加密的语义安全性规约到DDH（判定Diffie-Hellman）问题的困难性。',
                'content': '''定理：在DDH假设下，ElGamal加密方案是语义安全的（IND-CPA）。

证明：
1. ElGamal方案回顾：
   - 密钥生成：选择群G，生成元g，随机选x，公钥pk=(G,g,h=g^x)，私钥sk=x
   - 加密：Enc(pk,m) = (g^r, h^r * m)，r随机
   - 解密：Dec(sk,(c1,c2)) = c2 / c1^x

2. 规约构造：
   给定DDH挑战(g, g^a, g^b, T)，构造B模拟IND-CPA实验：
   - B设置pk = (G, g, h=g^a)
   - 敌手A提交m0, m1
   - B随机选b，计算密文(g^b, T * m_b)
   - 若T = g^{ab}（DDH元组），则密文是合法的
   - 若T是随机的，则密文与消息统计独立

3. 分析：
   Adv_CPA(A) = |Pr[A猜对|DDH] - Pr[A猜对|随机]| <= Adv_DDH(B)

4. DDH困难 => ElGamal IND-CPA安全''',
                'proof_type': 'reduction',
                'background': 'ElGamal加密方案是基于离散对数问题的公钥加密方案，由Taher ElGamal在1985年提出。',
                'logic_framework': '规约证明：DDH挑战嵌入到加密方案的安全实验中',
                'applicable_scenario': '适用于基于DDH假设的加密方案安全性分析',
                'key_points': 'DDH元组与随机元组的切换是规约的关键步骤',
                'author': dev2,
                'status': 'approved',
                'view_count': 178,
            },
            {
                'title': '安全多方计算协议的UC可组合安全证明',
                'description': '基于秘密共享的安全多方计算协议在UC框架下的可组合安全证明，涵盖半诚实模型和恶意模型。',
                'content': '''定理：基于Shamir秘密共享的BGW协议在诚实多数假设下，UC-实现了安全多方计算理想功能F_MPC。

证明概要：

1. 理想功能F_MPC定义：
   - 接收各方输入(x1,...,xn)
   - 计算f(x1,...,xn) = (y1,...,yn)
   - 将yi分发给参与方Pi
   - 腐败方输入可由模拟器替换

2. 协议描述（BGW协议）：
   - 输入共享阶段：各方使用(t,n)-Shamir秘密共享分享输入
   - 计算阶段：使用同态性质在份额上直接计算加法和乘法
   - 输出重构阶段：各方交换份额重构输出

3. 模拟器S的构造（半诚实模型，腐败方集合C，|C|<n/2）：
   - S从F_MPC获得腐败方的输出{yi}_{i in C}
   - S为每个门模拟腐败方看到的份额视图
   - 使用份额的随机性来保证模拟视图的一致性
   
4. 不可区分性论证：
   利用Shamir秘密共享的信息论安全性：
   任意t个份额与随机值不可区分
   => 模拟器S的输出与真实协议中腐败方的视图完美不可区分

5. 从半诚实到恶意模型：
   添加零知识证明确保各方行为正确
   GMW编译器技术''',
                'proof_type': 'composable',
                'background': '安全多方计算允许多个不互信的参与方共同计算一个函数，同时保护各自的输入隐私。',
                'logic_framework': 'UC框架：理想功能定义 -> 模拟器构造 -> 信息论/计算不可区分性',
                'applicable_scenario': '适用于需要在组合环境下保证隐私安全的多方计算协议',
                'key_points': '信息论安全的秘密共享是模拟器构造的基础，诚实多数假设是必要条件',
                'author': dev1,
                'status': 'approved',
                'view_count': 245,
            },
            {
                'title': '数字签名方案的EUF-CMA安全性规约证明',
                'description': '以Schnorr签名方案为例，展示如何将签名方案的存在不可伪造性（EUF-CMA）规约到离散对数问题。',
                'content': '''定理：在随机预言机模型下，如果离散对数问题是困难的，则Schnorr签名方案是EUF-CMA安全的。

证明（Forking Lemma技术）：

1. Schnorr签名方案：
   - 密钥生成：私钥x，公钥y=g^x
   - 签名：选随机k，R=g^k，e=H(m||R)，s=k-xe mod q
   - 验证：检查g^s * y^e = R

2. 规约构造（使用Forking Lemma）：
   给定离散对数挑战y=g^x，构造B如下：
   
   a) B将y设为公钥，模拟签名预言机和Hash预言机
   b) 对Hash查询H(m||R)：编程返回随机值e，记录(m,R,e)
   c) 对签名查询Sign(m)：选随机s,e，设R=g^s*y^e，编程H(m||R)=e
   d) 当A输出伪造(m*,sigma*)：
      - 回溯（rewinding）A到同一随机带
      - 给H(m*||R*)不同的响应e'
      - 获得两个有效签名(e,s)和(e',s')
      - 计算x = (s-s')/(e'-e) mod q

3. 成功概率分析（Forking Lemma）：
   若A的伪造成功概率为eps，则B解决DL的概率 >= eps^2/(2*q_H) - negl(n)
   其中q_H是Hash查询次数''',
                'proof_type': 'reduction',
                'background': 'EUF-CMA安全性是数字签名最标准的安全定义，要求敌手在自适应选择消息攻击下无法伪造新消息的签名。',
                'logic_framework': '规约证明 + Forking Lemma：利用回溯技术从两次执行中提取离散对数',
                'applicable_scenario': '适用于基于离散对数问题的签名方案安全性证明',
                'key_points': 'Forking Lemma的正确应用和概率损失分析',
                'author': dev2,
                'status': 'approved',
                'view_count': 192,
            },
            {
                'title': '不经意传输协议的UC安全证明',
                'description': '1-out-of-2不经意传输（OT）协议在UC框架下的可组合安全证明。',
                'content': '''定理：基于DDH假设的Peikert-Vaikuntanathan-Waters OT协议UC-实现了1-out-of-2 OT理想功能F_OT。

证明大纲：

1. 理想功能F_OT：
   - 发送方输入(m0, m1)
   - 接收方输入选择比特b
   - F_OT将m_b发送给接收方
   - 发送方不知道b，接收方不知道m_{1-b}

2. 协议步骤：
   - 公共参考串(CRS)：生成元g和随机元素h
   - 接收方：选择r，计算pk_b = g^r, pk_{1-b} = h/pk_b
   - 发送方：用pk_0加密m0，用pk_1加密m1
   - 接收方：用sk=r解密m_b

3. 模拟器构造（两种腐败场景）：
   
   场景A：腐败发送方
   - S获取发送方的(m0,m1)
   - S将(m0,m1)发送给F_OT
   - S模拟协议执行（CRS编程使得两个pk都可解密）
   
   场景B：腐败接收方
   - S获取接收方的选择比特b
   - S从F_OT获得m_b
   - S模拟CRS使得pk_{1-b}对应的密文不可解密

4. 安全性归约到DDH假设：
   CRS中(g, h, pk_0, pk_1)的分布在DDH假设下不可区分''',
                'proof_type': 'composable',
                'background': '不经意传输是安全多方计算的基本构建模块，在UC框架下证明OT的安全性对于构建更复杂的安全协议至关重要。',
                'logic_framework': 'UC框架 + CRS模型：利用公共参考串实现模拟器的编程自由度',
                'applicable_scenario': '适用于需要可组合安全性的不经意传输协议及其上层应用',
                'key_points': '双向模拟（腐败发送方和腐败接收方）的完备性是UC证明的核心挑战',
                'author': dev1,
                'status': 'approved',
                'view_count': 167,
            },
            {
                'title': '零知识证明系统的可靠性与零知识性规约证明',
                'description': '以Sigma协议为例，证明其具有特殊可靠性和诚实验证者零知识性。',
                'content': '''定理：Schnorr识别协议是一个具有特殊可靠性和诚实验证者零知识性的Sigma协议。

证明：

Part 1 - 特殊可靠性：
给定公钥y=g^x和两个接受转录(a,e,z)和(a,e',z')，其中e!=e'：
- 由验证等式：g^z = a * y^e 和 g^{z'} = a * y^{e'}
- 相除得：g^{z-z'} = y^{e-e'}
- 因此：x = (z-z')/(e-e') mod q
- 结论：从两个不同挑战的有效转录可以提取证据x

Part 2 - 诚实验证者零知识性（HVZK）：
构造模拟器M(y)：
- 随机选择e, z
- 计算a = g^z * y^{-e}
- 输出转录(a, e, z)

验证模拟分布与真实分布的等价性：
- 真实分布：k随机，a=g^k, e随机, z=k+xe mod q
- 模拟分布：z随机，e随机, a=g^z*y^{-e}
- 两者中(a,e,z)的联合分布完全相同（统计距离为0）

Part 3 - 从HVZK到全零知识（Fiat-Shamir变换后）：
在随机预言机模型下，通过编程H实现非交互零知识''',
                'proof_type': 'reduction',
                'background': '零知识证明允许证明者在不泄露任何额外信息的情况下，向验证者证明某个陈述的正确性。',
                'logic_framework': '分别证明可靠性（提取器构造）和零知识性（模拟器构造）',
                'applicable_scenario': '适用于基于离散对数的Sigma协议及其变体',
                'key_points': '特殊可靠性的代数提取和HVZK模拟器的分布等价性',
                'author': dev2,
                'status': 'approved',
                'view_count': 134,
            },
            {
                'title': '承诺方案的绑定性与隐藏性证明',
                'description': '基于离散对数的Pedersen承诺方案的完美隐藏性和计算绑定性证明。',
                'content': '''定理：Pedersen承诺方案满足完美隐藏性和计算绑定性（在离散对数假设下）。

Pedersen承诺方案：
- 公共参数：群G，阶q，生成元g, h（其中h的离散对数未知）
- 承诺：C(m,r) = g^m * h^r，其中r随机
- 打开：揭示(m, r)，验证C = g^m * h^r

完美隐藏性证明：
对任意消息m，承诺值C = g^m * h^r
由于r在Z_q上均匀随机，h^r在群G上均匀分布
=> C在G上均匀分布，与m完全无关
=> 信息论级别的隐藏性（完美隐藏）

计算绑定性证明（规约到离散对数）：
假设敌手A能找到(m,r)和(m',r')使得：
g^m * h^r = g^{m'} * h^{r'}，其中m != m'
=> g^{m-m'} = h^{r'-r}
=> 若r != r'，则 log_g(h) = (m-m')/(r'-r) mod q
=> 构造规约B：给定(g,h)，运行A，若A成功打破绑定性，B输出离散对数
=> Adv_bind(A) <= Adv_DL(B)
=> 离散对数困难 => 绑定性成立

注意：r=r'且m!=m'不可能（否则g^{m-m'}=1，而m-m'!=0 mod q）''',
                'proof_type': 'reduction',
                'background': '承诺方案是密码学的基本原语，广泛应用于零知识证明、安全多方计算等协议中。',
                'logic_framework': '信息论证明（隐藏性）+ 规约证明（绑定性）',
                'applicable_scenario': '适用于基于离散对数的承诺方案安全性分析',
                'key_points': '完美隐藏与计算绑定的权衡是承诺方案设计的基本原则',
                'author': dev1,
                'status': 'approved',
                'view_count': 145,
            },
        ]

        for case_data in cases_data:
            ProofCase.objects.get_or_create(
                title=case_data['title'],
                defaults=case_data
            )
        self.stdout.write(f'创建了 {len(cases_data)} 个证明案例')

        # 创建提示词模板
        templates_data = [
            {
                'name': '规约证明生成模板',
                'description': '用于生成标准规约证明的提示词模板，引导模型按照"假设-规约构造-概率分析"的框架输出证明',
                'content': '''请作为密码学规约证明专家，根据以下描述生成严格的规约证明：

密码学方案/协议描述：
{input}

请按照以下框架生成证明：
1. 安全定义：明确要证明的安全性质和对应的安全实验
2. 困难问题假设：指明所依赖的计算困难问题
3. 规约构造：详细描述规约算法B如何利用攻击者A来解决困难问题
   - B如何模拟安全实验的各个阶段
   - B如何嵌入困难问题实例
   - B如何从A的输出提取困难问题的解
4. 概率分析：严格计算规约的成功概率和优势损失
5. 结论：总结安全性证明的完整逻辑链

要求：逻辑严格，步骤完整，符号使用规范。''',
                'proof_type': 'reduction',
                'category': '证明生成',
                'author': dev1,
                'status': 'approved',
                'usage_count': 89,
            },
            {
                'name': 'UC可组合安全证明模板',
                'description': '基于UC框架的可组合安全证明模板，引导生成理想功能定义、模拟器构造和不可区分性证明',
                'content': '''请作为UC安全证明专家，根据以下协议描述生成UC框架下的可组合安全证明：

协议描述：
{input}

请按照UC证明标准框架输出：
1. 理想功能F定义：
   - 功能的输入输出接口
   - 对诚实方和腐败方的处理规则
   - 与模拟器的交互接口

2. 模拟器S的构造：
   - 针对每种腐败场景（腐败参与方子集）
   - S如何与理想功能交互
   - S如何在环境看来模拟真实协议

3. 不可区分性证明：
   - 混合论证（Game Hopping）
   - 每步跳转的计算不可区分性论证
   - 最终归约到底层假设

4. 安全性结论

要求：明确区分静态腐败和自适应腐败模型，注明CRS/RO等设置假设。''',
                'proof_type': 'composable',
                'category': '证明生成',
                'author': dev1,
                'status': 'approved',
                'usage_count': 67,
            },
            {
                'name': '证明逻辑漏洞检查模板',
                'description': '用于检查密码学证明中的逻辑漏洞，识别常见错误模式',
                'content': '''请作为密码学证明审查专家，仔细检查以下证明的逻辑正确性：

证明内容：
{input}

请从以下维度进行严格审查：
1. 定义一致性：使用的安全定义是否标准且一致
2. 假设合理性：所依赖的困难假设是否合理，是否有循环依赖
3. 规约正确性：规约算法的构造是否正确模拟了安全实验
4. 概率分析：优势的计算是否准确，是否有隐含的概率损失
5. 逻辑完整性：证明步骤之间的逻辑推导是否完整
6. 边界情况：是否遗漏了特殊情况的处理

对每个发现的问题，请给出：
- 问题所在的具体步骤
- 问题的严重程度（严重/中等/轻微）
- 修正建议''',
                'proof_type': 'general',
                'category': '逻辑校验',
                'author': dev2,
                'status': 'approved',
                'usage_count': 112,
            },
            {
                'name': '安全性定义解析模板',
                'description': '帮助用户理解和学习各种密码学安全性定义',
                'content': '''请作为密码学教育专家，详细解析以下安全性定义或密码学概念：

概念/定义：
{input}

请从以下方面进行解析：
1. 直觉理解：用通俗语言解释这个定义的含义
2. 形式化定义：给出严格的数学定义，包括安全实验的描述
3. 与其他定义的关系：比较相关的安全定义，说明强弱关系
4. 典型满足方案：列举满足此定义的经典密码学方案
5. 常见误解：指出学习者容易犯的错误
6. 应用场景：说明此安全定义在实际中的意义

要求：兼顾严格性和可读性。''',
                'proof_type': 'general',
                'category': '学习辅助',
                'author': dev2,
                'status': 'approved',
                'usage_count': 95,
            },
            {
                'name': '混合论证证明生成模板',
                'description': '专门用于生成Game-Hopping风格的混合论证证明',
                'content': '''请使用混合论证（Game Hopping）技术，为以下密码学方案生成安全证明：

方案描述：
{input}

请按照混合论证框架输出：
1. Game 0：定义原始安全实验
2. 逐步定义中间游戏（Game 1, Game 2, ...）
3. 对每一步跳转：
   - 清楚描述Game i和Game i+1的区别
   - 证明两个游戏的不可区分性
   - 指明使用的假设或引理
4. 最终Game：说明敌手的优势为0或可忽略
5. 综合：利用三角不等式得出最终安全结论

要求：每步跳转只做一个本质改变，保持证明的清晰和模块化。''',
                'proof_type': 'reduction',
                'category': '证明生成',
                'author': dev1,
                'status': 'approved',
                'usage_count': 56,
            },
            {
                'name': '协议形式化描述模板',
                'description': '将非形式化的协议描述转换为规范的形式化表述',
                'content': '''请将以下密码学协议的非形式化描述转换为标准的形式化表述：

非形式化描述：
{input}

请按照以下格式输出形式化描述：
1. 参与方定义：明确所有参与方及其角色
2. 安全参数：列出方案的安全参数
3. 公共参数/CRS：描述公共设置
4. 协议流程：
   - 使用箭头表示消息传递方向
   - 明确每步的计算操作
   - 标注所有随机性来源
5. 正确性要求：协议诚实执行的期望行为
6. 安全性目标：需要满足的安全性质

使用标准密码学符号和记号。''',
                'proof_type': 'general',
                'category': '形式化工具',
                'author': dev2,
                'status': 'approved',
                'usage_count': 43,
            },
        ]

        for tpl_data in templates_data:
            PromptTemplate.objects.get_or_create(
                name=tpl_data['name'],
                defaults=tpl_data
            )
        self.stdout.write(f'创建了 {len(templates_data)} 个提示词模板')

        # 创建学习笔记
        cases = ProofCase.objects.filter(status='approved')[:3]
        if cases.exists() and users:
            notes_data = [
                (users[0], cases[0], '规约证明的核心思想是反证法：假设方案不安全，利用攻击者构造解决困难问题的算法。关键在于规约算法B的构造，需要做到：1）完美模拟安全实验；2）正确嵌入困难问题实例；3）高效提取解。'),
                (users[1], cases[0], '理解规约证明需要注意优势的传递：如果A攻破方案的优势是eps，则B解决困难问题的优势至少是eps的某个多项式函数。这个损失（tightness loss）在实践中很重要。'),
                (users[0], cases[1], 'UC框架的核心优势是组合定理：如果协议pi UC-实现了功能F，那么在任何使用F的大协议中，可以安全地用pi替换F。这大大简化了复杂系统的安全分析。'),
                (users[2], cases[1], '模拟器S的构造是UC证明最具技术性的部分。S需要在不知道诚实方输入的情况下，产生与真实执行不可区分的视图。这通常需要额外的设置假设（如CRS）。'),
                (users[3], cases[2], 'ElGamal的IND-CPA证明是规约证明的经典范例。DDH假设的嵌入方式很巧妙：当T=g^{ab}时密文合法，T随机时密文与消息独立。'),
            ]
            for user, case, content in notes_data:
                Note.objects.get_or_create(
                    user=user, case=case,
                    defaults={'content': content}
                )
            self.stdout.write(f'创建了 {len(notes_data)} 条学习笔记')

        self.stdout.write(self.style.SUCCESS('数据初始化完成！'))
