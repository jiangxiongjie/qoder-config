# 代码模板（均从 analytics-core-service 真实产物提取，可直接套用）

占位符：`<CTX>` = 上下文聚合 artifactId（如 `analyticscontext`）；`<PKG>` = 业务包根（如 `cn.com.tcsoft.analytics.analyticscontext`，业务模块内全部用它）；`<SVCPKG>` = 服务根包（如 `cn.com.tcsoft.analytics`，仅启动类用）；`<域>` = 业务域，`Xxx` = 实体名。

## 1. 启动类（starter 模块，`<SVCPKG>.XxxApplication`，位于服务根包）

```java
package <SVCPKG>;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.client.discovery.EnableDiscoveryClient;
import org.springframework.cloud.openfeign.EnableFeignClients;
import org.springframework.scheduling.annotation.EnableAsync;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.transaction.annotation.EnableTransactionManagement;

@EnableDiscoveryClient
@EnableFeignClients(basePackages = {"<SVCPKG>"})
@SpringBootApplication(scanBasePackages = {"<SVCPKG>"})
@MapperScan("<PKG>.infrastructure.tunnel.database")
@EnableAsync
@EnableScheduling
@EnableTransactionManagement
public class AnalyticsApplication {
    public static void main(String[] args) {
        SpringApplication.run(AnalyticsApplication.class, args);
    }
}
```
- `scanBasePackages` 只需服务根包 `<SVCPKG>`（自动覆盖 `<SVCPKG>.<CTX>` 下全部子包）。
- `@MapperScan` 只扫 infrastructure 的 database 包。
- 若引入 Seata：`@SpringBootApplication(exclude = SeataAutoConfiguration.class)`，另配 XID 传播拦截器（见 acq 的 `SeataTransactionPropagationInterceptor`）。不需要就别引。

## 2. BaseRepository（domain.repository 根，全项目一份）

```java
package <PKG>.domain.repository;

public interface BaseRepository<T, ID> {
    T findById(ID id);
    T insert(T entity);
    T updateById(T entity);
    T saveOrUpdate(T entity);
    boolean removeById(ID id);
}
```

## 3. BaseRepositoryImpl（infrastructure.repository 根，全项目一份）

把 MyBatis-Plus 通用 CRUD 收敛在此，向上只暴露领域实体。子类只需实现 `mapper()/toDO()/toEntity()`。

```java
package <PKG>.infrastructure.repository;

import <PKG>.domain.repository.BaseRepository;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.TableInfo;
import com.baomidou.mybatisplus.core.metadata.TableInfoHelper;
import org.apache.commons.lang3.reflect.FieldUtils;
import java.io.Serializable;

public abstract class BaseRepositoryImpl<M extends BaseMapper<D>, D, T, ID extends Serializable>
        implements BaseRepository<T, ID> {

    protected abstract M mapper();
    protected abstract D toDO(T entity);
    protected abstract T toEntity(D dataObj);

    @Override public T findById(ID id) {
        D d = mapper().selectById(id);
        return d == null ? null : toEntity(d);
    }
    @Override public T insert(T entity) {
        D d = toDO(entity); mapper().insert(d); return toEntity(d);
    }
    @Override public T updateById(T entity) {
        D d = toDO(entity); mapper().updateById(d); return toEntity(d);
    }
    @Override public T saveOrUpdate(T entity) {
        D d = toDO(entity);
        Serializable idVal = pkVal(d);
        if (idVal == null || mapper().selectById(idVal) == null) mapper().insert(d);
        else mapper().updateById(d);
        return toEntity(d);
    }
    @Override public boolean removeById(ID id) { return mapper().deleteById(id) > 0; }

    @SuppressWarnings("unchecked")
    private Serializable pkVal(D dataObj) {
        TableInfo ti = TableInfoHelper.getTableInfo(dataObj.getClass());
        if (ti == null || ti.getKeyProperty() == null) return null;
        try { return (Serializable) FieldUtils.readField(dataObj, ti.getKeyProperty(), true); }
        catch (IllegalAccessException e) { throw new IllegalStateException("读取主键失败: " + ti.getKeyProperty(), e); }
    }
}
```

## 4. 领域 Entity（domain.model.<域>，纯 POJO，无 MP 注解）

```java
package <PKG>.domain.model.<域>;

import com.fasterxml.jackson.annotation.JsonFormat;
import com.fasterxml.jackson.databind.annotation.JsonSerialize;
import com.fasterxml.jackson.databind.ser.std.ToStringSerializer;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;
import lombok.Data;
import java.util.Date;

@Data
@ApiModel
public class Xxx {
    @JsonSerialize(using = ToStringSerializer.class)
    @ApiModelProperty(value = "ID")
    private Long id;

    @ApiModelProperty(value = "名称")
    private String name;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createTime;
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date updateTime;
}
```
**注意**：Entity 上**不能有** `@TableName/@TableId/@TableField`，也不能 `extends Model<T>`。这些全部下沉到 DO。

## 5. DO（infrastructure.tunnel.dataobject.<域>，承载所有 MP 注解）

```java
package <PKG>.infrastructure.tunnel.dataobject.<域>;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.annotations.ApiModel;
import io.swagger.annotations.ApiModelProperty;
import lombok.Data;
import java.util.Date;

@Data
@ApiModel
@TableName("xxx")
public class XxxDO {
    @TableId(type = IdType.ASSIGN_ID)
    @ApiModelProperty(value = "ID")
    private Long id;

    @ApiModelProperty(value = "名称")
    private String name;

    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createTime;
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date updateTime;
}
```
逻辑删除字段用 `@TableLogic`；自动填充用 `@TableField(fill = ...)`。**新表主键用 `ASSIGN_ID`（雪花）**；存量自增表（`AUTO`）保留不动并记录——家族实测允许存量折衷，新代码不得引入 `AUTO`。

## 6. Mapper（infrastructure.tunnel.database.<域>，泛型是 DO）

```java
package <PKG>.infrastructure.tunnel.database.<域>;

import <PKG>.infrastructure.tunnel.dataobject.<域>.XxxDO;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface XxxMapper extends BaseMapper<XxxDO> {
    // 自定义分页查询：入参/出参用领域类型或 DTO，不要用 DO 泄漏到上层
}
```

## 7. Repository 接口（domain.repository.<域>）

```java
package <PKG>.domain.repository.<域>;

import <PKG>.domain.model.<域>.Xxx;
import <PKG>.domain.repository.BaseRepository;
import com.baomidou.mybatisplus.core.metadata.IPage;

public interface XxxRepository extends BaseRepository<Xxx, Long> {
    IPage<Xxx> pageByCondition(long current, long size, String name);
}
```
`IPage` 出现在 domain 是与 acq 一致的**接受折中**（domain 因此依赖 mybatis-plus-extension）。

## 8. RepositoryImpl（infrastructure.repository.<域>）

```java
package <PKG>.infrastructure.repository.<域>;

import <PKG>.domain.model.<域>.Xxx;
import <PKG>.domain.repository.<域>.XxxRepository;
import <PKG>.infrastructure.repository.BaseRepositoryImpl;
import <PKG>.infrastructure.tunnel.database.<域>.XxxMapper;
import <PKG>.infrastructure.tunnel.dataobject.<域>.XxxDO;
import cn.com.tcsoft.common.utils.DataConvertUtil;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.apache.commons.lang3.StringUtils;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
public class XxxRepositoryImpl
        extends BaseRepositoryImpl<XxxMapper, XxxDO, Xxx, Long>
        implements XxxRepository {

    private final XxxMapper mapper;

    @Override protected XxxMapper mapper() { return mapper; }
    @Override protected XxxDO toDO(Xxx e) { return DataConvertUtil.copy(e, XxxDO.class); }
    @Override protected Xxx toEntity(XxxDO d) { return DataConvertUtil.copy(d, Xxx.class); }

    @Override
    public IPage<Xxx> pageByCondition(long current, long size, String name) {
        Page<XxxDO> page = new Page<>(current, size);
        IPage<XxxDO> r = mapper.selectPage(page, Wrappers.<XxxDO>lambdaQuery()
                .like(StringUtils.isNotBlank(name), XxxDO::getName, name)
                .orderByDesc(XxxDO::getUpdateTime));
        return DataConvertUtil.copy(r, Xxx.class);
    }
}
```
多租户/多馆隔离：查询条件强制拼 `orgId`（`HeaderUtil.getOrgId()`），写库前 set `libId`（`HeaderUtil.getUserInfo().getLibId()`）——按参考项目实际是否有该机制决定。

## 9. app Service 接口（app.api.<域>，不 extends IService）

```java
package <PKG>.app.api.<域>;

import <PKG>.client.api.dto.<域>.XxxFormDTO;
import <PKG>.client.api.dto.<域>.XxxSearchDTO;
import <PKG>.client.api.odto.<域>.XxxListODTO;
import <PKG>.client.api.odto.<域>.XxxODTO;
import <PKG>.domain.model.<域>.Xxx;
import com.baomidou.mybatisplus.core.metadata.IPage;

public interface XxxService {   // 注意：无 I 前缀（家族规范）
    Xxx saveOrUpdate(XxxFormDTO dto, Long id);
    XxxODTO detail(Long id);
    void delete(Long id);
    IPage<XxxListODTO> page(XxxSearchDTO dto);
}
```

## 10. app ServiceImpl（app.service.<域>，注入 Repository，无 MyBatis-Plus）

```java
package <PKG>.app.service.<域>;

import <PKG>.app.api.<域>.XxxService;
import <PKG>.client.api.dto.<域>.*;
import <PKG>.client.api.odto.<域>.*;
import <PKG>.common.enums.RestEnum;
import <PKG>.domain.model.<域>.Xxx;
import <PKG>.domain.repository.<域>.XxxRepository;
import cn.com.tcsoft.common.exception.RestException;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.BeanUtils;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.*;

@Service
@RequiredArgsConstructor
public class XxxServiceImpl implements XxxService {

    private final XxxRepository repository;

    @Override
    @Transactional(rollbackFor = Exception.class)   // 家族规范：必须带 rollbackFor
    public Xxx saveOrUpdate(XxxFormDTO dto, Long id) {
        Xxx e = new Xxx();
        BeanUtils.copyProperties(dto, e);
        e.setUpdateTime(new Date());
        if (id == null) { e.setCreateTime(new Date()); return repository.insert(e); }
        e.setId(id);
        return repository.updateById(e);
    }

    @Override
    public XxxODTO detail(Long id) {
        Xxx e = repository.findById(id);
        if (e == null) throw new RestException(RestEnum.DATA_NOT_EXIST.getCode(), "ID：[" + id + "]不存在");
        XxxODTO vo = new XxxODTO();
        BeanUtils.copyProperties(e, vo);
        return vo;
    }

    @Override public void delete(Long id) { repository.removeById(id); }

    @Override
    public IPage<XxxListODTO> page(XxxSearchDTO dto) {
        IPage<Xxx> src = repository.pageByCondition(dto.getCurrent(), dto.getSize(), dto.getName());
        IPage<XxxListODTO> out = new Page<>(dto.getCurrent(), dto.getSize());
        List<XxxListODTO> records = new ArrayList<>();
        for (Xxx r : src.getRecords()) {
            XxxListODTO vo = new XxxListODTO();
            BeanUtils.copyProperties(r, vo);
            records.add(vo);
        }
        out.setRecords(records);
        out.setTotal(src.getTotal());
        out.setPages(src.getPages());
        return out;
    }
}
```

## 11. Controller（entry.service.<域>，extends BaseController，addRestData 包装）

```java
package <PKG>.entry.service.<域>;

import <PKG>.app.api.<域>.XxxService;
import <PKG>.client.api.dto.<域>.*;
import <PKG>.client.api.odto.<域>.*;
import <PKG>.common.controller.BaseController;
import <PKG>.domain.model.<域>.Xxx;
import cn.com.tcsoft.common.model.vo.RestData;
import com.baomidou.mybatisplus.core.metadata.IPage;
import io.swagger.annotations.Api;
import io.swagger.annotations.ApiOperation;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;
import javax.validation.Valid;

@RestController
@Api(tags = "Xxx 管理")
@RequestMapping("/xxx")
public class XxxController extends BaseController {

    @Autowired
    private XxxService xxxService;

    @GetMapping("/page")
    @ApiOperation(value = "分页", response = XxxListODTO.class)
    public RestData<IPage<XxxListODTO>> page(XxxSearchDTO dto) {
        return addRestData(xxxService.page(dto));
    }

    @GetMapping("/{id}")
    @ApiOperation(value = "详情", response = XxxODTO.class)
    public RestData<XxxODTO> detail(@PathVariable Long id) {
        return addRestData(xxxService.detail(id));
    }

    @PostMapping
    @ApiOperation(value = "新增", response = Xxx.class)
    public RestData<Xxx> add(@RequestBody @Valid XxxFormDTO dto) {
        return addRestData(xxxService.saveOrUpdate(dto, null));
    }

    @PostMapping("/{id}")                       // 家族规范：编辑用 POST /{id}，不用 PUT
    @ApiOperation(value = "编辑", response = Xxx.class)
    public RestData<Xxx> update(@PathVariable Long id, @RequestBody @Valid XxxFormDTO dto) {
        return addRestData(xxxService.saveOrUpdate(dto, id));
    }

    @PostMapping("/delete/{id}")                // 家族规范：删除走 POST /delete/{id}
    @ApiOperation(value = "删除")
    public RestData<?> delete(@PathVariable Long id) {
        xxxService.delete(id);
        return addRestData(null);
    }
}
```

## 12. 出站 Feign 接口（client.api.<域>，仅在有跨服务调用时建）

```java
package <PKG>.client.api.<域>;

import cn.com.tcsoft.common.model.vo.RestData;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

@FeignClient(value = "目标服务名", url = "${feign.instances.目标服务名:}",
             path = "/xxx", contextId = "XxxFeignClient", fallback = XxxFeignFallback.class)
public interface XxxFeignClient {
    @GetMapping("/detail")
    RestData<XxxODTO> detail(@RequestParam("id") Long id);
}
```
`url = "${feign.instances.xxx:}"` 提供直连兜底。**入站**双契约（本服务对外暴露的 `I*ServiceI` 给别的服务 Feign 调用）只有在确有外部调用方时才建；analytics 项目实测无外部调用方，全部取消，Controller 不 implements 任何 Feign 接口。

## 13. biz-center-common 常用类速查

| 用途 | 类 |
|---|---|
| 统一响应 | `cn.com.tcsoft.common.model.vo.RestData<T>` |
| 统一异常 | `cn.com.tcsoft.common.exception.RestException` |
| 对象转换 | `cn.com.tcsoft.common.utils.DataConvertUtil.copy(src, Target.class)`（支持 IPage 整体转换） |
| 结果码枚举 | `cn.com.tcsoft.common.enums.ResultStateEnum` |
| 请求头/用户信息 | `HeaderUtil.getUserInfo()/getOrgId()`（多租户隔离用） |
| i18n | `I18nUtil.getString("错误码")` |

`BaseController` 在 analytics 项目里是**自研**放在 `<PKG>.common.controller`（提供 `addRestData(...)` 多个重载 + `getUserInfo()`），因为 biz-center-common 未必提供同名基类。迁移时先反编译/查 biz-center-common 的真实签名，缺什么就在 common 里补齐，别假设。
