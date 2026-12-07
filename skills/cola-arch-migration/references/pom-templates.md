# POM 模板（从 analytics-core-service 真实 pom 提取；2026-10 收拢为 context 聚合层套法）

占位符：`<AID>` = 根 artifactId（如 `analytics-core-service`）；`<CTX>` = 上下文聚合 artifactId（如 `analyticscontext`）；`<VER>` = 版本（如 `1.3.2`）；`<BOM-VER>` = 父 BOM 版本（如 `tc-1.0.1-SNAPSHOT`）。

**前置校验**：动手前确认 `cn.com.tcsoft:biz-center-dependencies:<BOM-VER>` 和 `cn.com.tcsoft:biz-center-common:<BOM-VER>` 已发布到私服 `http://j.tcsoft.info:58080/nexus`。用 `mvn validate` 验证能拉到。

## 结构总览

```
<AID>/                         (root pom: packaging=pom)
├── <CTX>/                     (聚合 pom: artifactId=<CTX>)
│   ├── pom.xml                (parent = <AID>)
│   ├── <CTX>-common …         (6 个业务模块；parent = <CTX>)
│   └── <CTX>-entry
└── <AID>-starter/             (parent = <AID>；聚合依赖 <CTX>-* 六个模块)
```

## 根 pom（packaging=pom）

```xml
<project ...>
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>cn.com.tcsoft</groupId>
        <artifactId>biz-center-dependencies</artifactId>
        <version><BOM-VER></version>
        <relativePath/>
    </parent>

    <groupId>cn.com.tcsoft</groupId>
    <artifactId><AID></artifactId>
    <version><VER></version>
    <packaging>pom</packaging>

    <modules>
        <module><CTX></module>
        <module><AID>-starter</module>
    </modules>

    <properties>
        <nacos.client.version>1.3.2</nacos.client.version>
        <!-- 版本属性名随项目（analytics 项目为 analytics-core-service.version） -->
        <aid.version><VER></aid.version>
    </properties>

    <dependencyManagement>
        <dependencies>
            <!-- biz-center-common：排除 nacos-client 以锁定 1.3.2（服务端未开 9848 端口时的兼容处理） -->
            <dependency>
                <groupId>cn.com.tcsoft</groupId>
                <artifactId>biz-center-common</artifactId>
                <version><BOM-VER></version>
                <exclusions>
                    <exclusion>
                        <groupId>com.alibaba.nacos</groupId>
                        <artifactId>nacos-client</artifactId>
                    </exclusion>
                </exclusions>
            </dependency>
            <!-- 6 个业务子模块版本统一管理，每个都用 ${aid.version} -->
            <dependency>
                <groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId><version>${aid.version}</version>
            </dependency>
            <!-- ...client/domain/infrastructure/app/entry 同上... -->
            <dependency>
                <groupId>cn.com.tcsoft</groupId><artifactId><AID>-starter</artifactId><version>${aid.version}</version>
            </dependency>
        </dependencies>
    </dependencyManagement>

    <repositories>
        <repository>
            <id>tcc-maven-public</id>
            <url>http://j.tcsoft.info:58080/nexus/repository/maven-public/</url>
            <releases><enabled>true</enabled></releases>
            <snapshots><enabled>true</enabled></snapshots>
        </repository>
        <!-- 如项目用到 spire.doc 等，加 e-iceblue 私仓 -->
    </repositories>

    <!-- 可选：docker profile（spotify docker-maven-plugin）。若走公司 CI/PaaS 镜像构建则删除，
         不要保留硬编码内网 IP 的 docker.host（老项目的技术债，别照搬）。 -->
</project>
```

> 老项目根 pom 里的 `docker-push-when-install`（`mvn install` 直接推镜像到硬编码 IP）是技术债，新项目**不要照搬**，镜像构建交给 CI。

## 聚合 pom（<CTX>，parent = 根 pom）

```xml
<project ...>
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>cn.com.tcsoft</groupId>
        <artifactId><AID></artifactId>
        <version><VER></version>
    </parent>
    <artifactId><CTX></artifactId>
    <packaging>pom</packaging>
    <name>XxxContext</name>
    <modules>
        <module><CTX>-common</module>
        <module><CTX>-client</module>
        <module><CTX>-domain</module>
        <module><CTX>-infrastructure</module>
        <module><CTX>-app</module>
        <module><CTX>-entry</module>
    </modules>
</project>
```

## 业务子模块 poms（parent 统一为 <CTX>）

```xml
<parent>
    <groupId>cn.com.tcsoft</groupId>
    <artifactId><CTX></artifactId>
    <version><VER></version>
</parent>
```

### common —— `<CTX>-common`
```xml
<artifactId><CTX>-common</artifactId>
<dependencies>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId>biz-center-common</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter</artifactId></dependency>
    <dependency><groupId>org.springframework</groupId><artifactId>spring-context</artifactId></dependency>
    <dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-extension</artifactId></dependency>
    <dependency><groupId>org.apache.commons</groupId><artifactId>commons-lang3</artifactId></dependency>
    <dependency><groupId>com.fasterxml.jackson.core</groupId><artifactId>jackson-databind</artifactId></dependency>
    <dependency><groupId>org.projectlombok</groupId><artifactId>lombok</artifactId></dependency>
    <!-- 如老项目用 Shiro：shiro-spring -->
</dependencies>
```
只依赖 `biz-center-common`，**不得**依赖任何业务模块。

### domain —— `<CTX>-domain`
```xml
<artifactId><CTX>-domain</artifactId>
<dependencies>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId>biz-center-common</artifactId></dependency>
    <dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-extension</artifactId></dependency>
    <dependency><groupId>org.projectlombok</groupId><artifactId>lombok</artifactId></dependency>
</dependencies>
```
**禁止**依赖 client/infrastructure/app/entry/starter。

### infrastructure —— `<CTX>-infrastructure`
```xml
<artifactId><CTX>-infrastructure</artifactId>
<dependencies>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-domain</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId></dependency>
    <dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-boot-starter</artifactId></dependency>
    <dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-extension</artifactId></dependency>
    <dependency><groupId>com.github.jsqlparser</groupId><artifactId>jsqlparser</artifactId><version>3.1</version></dependency>
    <dependency><groupId>com.alibaba</groupId><artifactId>druid-spring-boot-starter</artifactId></dependency>
    <!-- 多源 DB 驱动集中在这里声明（按项目实际保留）：
         mysql-connector-java / DmJdbcDriver18(达梦) / vertica / ojdbc6 / clickhouse-jdbc / HgdbJdbc(瀚高) -->
</dependencies>
```
**禁止**依赖 client/app/entry/starter。

### client —— `<CTX>-client`
```xml
<artifactId><CTX>-client</artifactId>
<dependencies>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId></dependency>
    <!-- 理想只依赖 common（acq 如此）；仅当 DTO 内嵌 Entity 时才依赖 domain（记为待改进技术债） -->
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-domain</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId>biz-center-common</artifactId></dependency>
    <dependency><groupId>org.springframework.cloud</groupId><artifactId>spring-cloud-starter-openfeign</artifactId></dependency>
    <dependency><groupId>org.springframework</groupId><artifactId>spring-web</artifactId></dependency>
    <dependency><groupId>io.swagger</groupId><artifactId>swagger-annotations</artifactId><version>1.5.20</version></dependency>
    <dependency><groupId>javax.validation</groupId><artifactId>validation-api</artifactId></dependency>
</dependencies>
```
新建 DTO 尽量自包含，避免 client→domain。

### app —— `<CTX>-app`
```xml
<artifactId><CTX>-app</artifactId>
<dependencies>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-client</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-domain</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-infrastructure</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId>biz-center-common</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter</artifactId></dependency>
    <dependency><groupId>org.springframework</groupId><artifactId>spring-tx</artifactId></dependency>
    <dependency><groupId>com.baomidou</groupId><artifactId>mybatis-plus-extension</artifactId></dependency>
    <!-- 业务依赖按需：caffeine / druid / easyexcel / hutool-all / commonmark / freemarker / dashscope-sdk 等 -->
    <dependency><groupId>org.projectlombok</groupId><artifactId>lombok</artifactId></dependency>
</dependencies>
```
**禁止**依赖 entry/starter。老项目里散在各处的第三方业务依赖按实际使用归到 app。

### entry —— `<CTX>-entry`
```xml
<artifactId><CTX>-entry</artifactId>
<dependencies>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-client</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-app</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId>biz-center-common</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>
    <dependency><groupId>io.swagger</groupId><artifactId>swagger-annotations</artifactId><version>1.5.20</version></dependency>
    <dependency><groupId>javax.validation</groupId><artifactId>validation-api</artifactId></dependency>
</dependencies>
```

## starter pom（parent = 根 pom）

```xml
<artifactId><AID>-starter</artifactId>
<packaging>jar</packaging>
<dependencies>
    <!-- 6 个业务模块全依赖（或只依赖 entry，靠传递依赖拉起其余） -->
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-entry</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-app</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-infrastructure</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-domain</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-client</artifactId></dependency>
    <dependency><groupId>cn.com.tcsoft</groupId><artifactId><CTX>-common</artifactId></dependency>

    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-actuator</artifactId></dependency>
    <dependency><groupId>com.alibaba.cloud</groupId><artifactId>spring-cloud-starter-alibaba-nacos-discovery</artifactId></dependency>
    <dependency><groupId>com.alibaba.cloud</groupId><artifactId>spring-cloud-starter-alibaba-nacos-config</artifactId></dependency>
    <dependency><groupId>org.springframework.cloud</groupId><artifactId>spring-cloud-starter-openfeign</artifactId></dependency>
    <!-- sentinel 按需 -->
</dependencies>
<build>
    <finalName>${project.artifactId}-${project.version}</finalName>
    <plugins>
        <plugin>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-maven-plugin</artifactId>
            <version>2.3.12.RELEASE</version>
            <executions><execution><goals><goal>repackage</goal></goals></execution></executions>
        </plugin>
    </plugins>
</build>
```

## bootstrap.yml 要点（starter resources）

```yaml
spring:
  application:
    name: <AID>
    subsystemid: <子系统ID>      # 参照 acq 规则分配
  profiles:
    active: local
server:
  port: <保留源项目端口>
```
`bootstrap-{local,dev,test,prod}.yml`：Nacos discovery + config 地址、namespace、shared-configs（`<AID>-{env}.yml` / `common-config.yml` / `redis-config.yml` 等）。data-id 里的服务名要同步改成新 artifactId。
